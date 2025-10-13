from bson import ObjectId
from fastapi import HTTPException, Depends
from datetime import datetime, timezone
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorClient

from database import get_database
from models.pydantics.users_model import UserCreate, UserResponse, UsersResponse, RecentReview, UserLogin
from models.db.users_db import User
from models.pydantics.auth_model import TokenResponse
from utils.token import get_hashed_password, verify_hashed_password
from utils.token import create_access_token, create_refresh_token
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


class UserService:
    def __init__(self, db: AsyncIOMotorClient):
        self.db = db
        self.collection = db.users
        self.book_collection = db.books
        self.author_collection = db.author
        self.review_collection = db.reviews
        self.category_collection = db.category

    async def login(self, user_data: UserLogin):
        user_service = UserService(self.db)
        user = await user_service.collection.find_one({"username": user_data.username})
        if not user:
            raise HTTPException(status_code=401, detail="Invalid username")
        
        if not verify_password(user_data.password, user["password"]):
            raise HTTPException(status_code=401, detail="Invalid password")

        access_token = create_access_token({"user_id": user["id"], "username": user["username"]})
        refresh_token = create_refresh_token({"user_id": user["id"], "username": user["username"]})

        return TokenResponse(id=user["id"], access_token=access_token, refresh_token=refresh_token)

    async def retrieve_users(self, limit: int = 20, offset: int = 0, search: Optional[str] = None) -> UsersResponse:
        query = {}
        if search:
            query = {"$or": [
                {"username": {"$regex": search, "$options": "i"}},
                {"email": {"$regex": search, "$options": "i"}}
            ]}
        total_count = await self.collection.count_documents(query)
        cursor = self.collection.find(query).skip(offset).limit(limit)
        users_list = await cursor.to_list(length=limit)

        results = [UserResponse(**user) for user in users_list]

        next_url = f"/users/?limit={limit}&offset={offset+limit}" if offset + limit < total_count else None
        prev_url = f"/users/?limit={limit}&offset={max(0, offset - limit)}" if offset > 0 else None

        return UsersResponse(
            count=total_count,
            next=next_url,
            previous=prev_url,
            results=results
        )
    

    async def create_user(self, user_create: UserCreate) -> UserResponse:
        existing_user = await self.collection.find_one({
            "$or": [{"username": user_create.username}, {"email": user_create.email}]
        })

        if existing_user:
            if existing_user.get("username") == user_create.username:
                raise HTTPException(status_code=400, detail="Username already exists")
            else:
                raise HTTPException(status_code=400, detail="Email already exists")

        last_user = await self.collection.find_one(
            {"id": {"$exists": True}},
            sort=[("id", -1)]
        )
        new_id = last_user["id"] + 1 if last_user else 1

        user_dict = user_create.model_dump()
        user_dict["password"] = hash_password(user_dict["password"])
        user_dict["id"] = new_id
        user_dict["review_count"] = 0
        user_dict["created_at"] = datetime.now(timezone.utc)
        user_dict["updated_at"] = datetime.now(timezone.utc)

        result = await self.collection.insert_one(user_dict)
        return await self.retrieve_user(user_dict["id"])

    async def retrieve_user(self, user_id: int) -> UserResponse:
        user = await self.collection.find_one({"id": user_id})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        user = await self.collection.find_one({"id": user_id})

        recent_reviews = []
        reviews_cursor = self.review_collection.find(
            {"user_id": user["id"]}
        ).sort("created_at", -1).limit(3)

        async for review in reviews_cursor:
            book = await self.book_collection.find_one({"id": review["book_id"]})
            book_name = book.get("name", "Unknown") if book else "Unknown"

            recent_reviews.append({
                "book_id": review["book_id"],
                "book_name": book_name,
                "rating": review["rating"],
                "comment": review.get("comment"),
                "created_at": review["created_at"],
            })

        user["recent_reviews"] = recent_reviews

        
        user["review_count"] = await self.review_collection.count_documents({
            "user_id": user["id"]
        })

        return UserResponse(**user)

    async def update_user(self, user_id: int, user_update: UserCreate) -> UserCreate:
        user = await self.collection.find_one({"id": user_id})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        update_data = user_update.model_dump(exclude_unset=True)

        if "username" in update_data:
            existing = await self.collection.find_one({
                "username": update_data["username"],
                "id": {"$ne": user_id}
            })
            if existing:
                raise HTTPException(status_code=400, detail="Username already exists")

        if "email" in update_data:
            existing = await self.collection.find_one({
                "email": update_data["email"],
                "id": {"$ne": user_id}
            })
            if existing:
                raise HTTPException(status_code=400, detail="Email already exists")

        update_data["updated_at"] = datetime.now(timezone.utc)

        await self.collection.update_one(
            {"id": user_id},
            {"$set": update_data}
        )

        return await self.retrieve_user(user_id)

