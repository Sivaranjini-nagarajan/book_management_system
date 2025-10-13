from motor.motor_asyncio import AsyncIOMotorClient
from fastapi import HTTPException
from datetime import datetime
from bson import ObjectId
from typing import List, Optional

from models.pydantics.author_model import AuthorResponse, CreateAuthor, UpdateAuthor, AuthorsResponse
from models.pydantics.books_model import BaseSchema

class AuthorService:

    def __init__(self, db: AsyncIOMotorClient):
        self.db = db
        self.collection = self.db.author
        self.book_collection = self.db.books

    async def create_author(self, data: CreateAuthor) -> AuthorResponse:
        author_dict = data.model_dump()
        author_dict["created_at"] = datetime.utcnow()
        author_dict["updated_at"] = datetime.utcnow()
        author_dict["book_count"] = 0

        if "id" not in author_dict or not isinstance(author_dict["id"], int):
            raise HTTPException(status_code=400, detail="Author ID must be provided as an integer")

        existing = await self.collection.find_one({"id": author_dict["id"]})
        if existing:
            raise HTTPException(status_code=400, detail="Author with this ID already exists")

        result = await self.collection.insert_one(author_dict)
        return AuthorResponse(**author_dict)

    async def retrieve_authors(self, limit: int = 20, offset: int = 0, search: Optional[str] = None) -> AuthorsResponse:
        query = {}
        if search:
            query["name"] = {"$regex": search, "$options": "i"}

        total = await self.collection.count_documents(query)
        cursor = self.collection.find(query).skip(offset).limit(limit)

        authors_list = []
        async for author in cursor:
            authors_list.append(author)

        return AuthorsResponse(
            count=total,
            next=f"/authors/?limit={limit}&offset={offset + limit}" if offset + limit < total else None,
            previous=f"/authors/?limit={limit}&offset={max(0, offset - limit)}" if offset > 0 else None,
            results=[AuthorResponse(**author) for author in authors_list]
        )

    async def retrieve_author(self, author_id: int) -> AuthorResponse:
        author = await self.collection.find_one({"id": author_id})
        if not author:
            raise HTTPException(status_code=404, detail="Author not found")
        return AuthorResponse(**author)

    async def update_author(self, author_id: int, data: UpdateAuthor) -> AuthorResponse:
        author = await self.collection.find_one({"id": author_id})
        if not author:
            raise HTTPException(status_code=404, detail="Author not found")

        update_data = data.model_dump(exclude_unset=True)
        update_data["updated_at"] = datetime.utcnow()
        await self.collection.update_one({"id": author_id}, {"$set": update_data})
        updated_author = await self.collection.find_one({"id": author_id})
        return AuthorResponse(**updated_author)

