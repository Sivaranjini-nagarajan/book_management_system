from typing import List, Optional
from bson import ObjectId
from fastapi import HTTPException
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorClient

from models.db.reviews_db import Review
from models.pydantics.auth_model import TokenPayload
from models.pydantics.reviews_model import ReviewCreate, ReviewUpdate, ReviewResponse, ReviewsResponse, UserInfo

class ReviewService:
    def __init__(self, db: AsyncIOMotorClient):
        self.db = db
        self.collection = db.reviews
        self.book_collection = db.books
        self.user_collection = db.users

    async def create_review(
        self,
        book_id: int,
        user: TokenPayload,
        review_data: ReviewCreate
    ) -> ReviewResponse:
        review_doc = review_data.model_dump()
        review_doc.update({
            "id": review_doc.get("id") or int(datetime.now().timestamp()),
            "book_id": book_id,
            "user_id": user.user_id,
            "username": getattr(user, "username", "unknown"),
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        })

        await self.collection.insert_one(review_doc)
        return ReviewResponse(**review_doc)


    async def retrieve_review(self, book_id: int, review_id: int) -> ReviewResponse:
        review = await self.collection.find_one({"book_id": book_id, "id": review_id})
        if not review:
            raise Exception("Review not found")
        return ReviewResponse(**review)

    async def retrieve_reviews(
        self,
        book_id: int,
        limit: int = 20,
        offset: int = 0,
        rating: Optional[int] = None,
        order_by: str = "newest"
    ) -> ReviewsResponse:

        query = {"book_id": book_id}
        if rating:
            query["rating"] = rating

        sort_field = ("created_at", -1) if order_by == "newest" else ("rating", -1)

        total_count = await self.collection.count_documents(query)

        cursor = self.collection.find(query).sort([sort_field]).skip(offset).limit(limit)
        reviews_list = await cursor.to_list(length=limit)

        results = []
        for r in reviews_list:
            user_dict = r.get("user", {"id": 0, "username": "unknown"})
            results.append(
                ReviewResponse(
                    id=r["id"],
                    book_id=r["book_id"],
                    user_id=user_dict.get("id"),
                    username=user_dict.get("username"),
                    rating=r["rating"],
                    title=r["title"],
                    content=r["content"],
                    created_at=r["created_at"],
                    updated_at=r["updated_at"]
                )
            )

        next_url = f"/books/{book_id}/reviews?limit={limit}&offset={offset + limit}" if offset + limit < total_count else None
        prev_url = f"/books/{book_id}/reviews?limit={limit}&offset={max(0, offset - limit)}" if offset > 0 else None

        return ReviewsResponse(
            count=total_count,
            next=next_url,
            previous=prev_url,
            results=results
        )

    '''async def retrieve_review(self, book_id: int, review_id: int) -> ReviewResponse:
        cursor = self.collection.find({"book_id": book_id})
        if not cursor: 
            raise HTTPException(status_code=404, detail="Invalid book ID")

        review = await self.collection.find_one({
            "id": review_id,
            "book_id": book_id
        })
        if not review:
            raise HTTPException(status_code=404, detail="Review not found")
        review["id"] = review.get("id")
        return ReviewResponse(**review)'''

    async def update_review(self, book_id: int, review_id: int, user_id: int, review: ReviewUpdate) -> ReviewResponse:
        cursor = self.collection.find({"book_id": book_id})
        if not cursor: 
            raise HTTPException(status_code=404, detail="Invalid book ID")

        existing_review = await self.collection.find_one({
            "id": review_id,
            "book_id": book_id,
            "user_id": user_id
        })
        if not existing_review:
            raise HTTPException(status_code=404, detail="Review not found or not authorized")

        update_data = review.model_dump(exclude_unset=True)
        update_data["updated_at"] = datetime.now(timezone.utc)

        await self.collection.update_one(
            {"id": review_id},
            {"$set": update_data}
        )

        return await self.retrieve_review(book_id,review_id)
