from datetime import datetime, timezone
from fastapi import HTTPException
from motor.motor_asyncio import AsyncIOMotorClient
from typing import List, Optional

from models.pydantics.categories_model import CategoryResponse, CategoriesResponse, TopBooksSchema, AuthorSchema, CategoryCreate, CategoryUpdate
from models.db.categories_db import Category

class CategoryService:

    def __init__(self, db: AsyncIOMotorClient):
        self.db = db
        self.collection = db.category
        self.book_collection = db.books
        self.author_collection = db.author

    async def _generate_next_id(self):
        last_doc = await self.collection.find().sort("id", -1).limit(1).to_list(length=1)
        if last_doc:
            return last_doc[0]["id"] + 1
        return 1

    async def retrieve_categories(self, limit: int = 50, offset: int = 0) -> CategoriesResponse:
        total = await self.collection.count_documents({})
        categories_cursor = self.collection.find().skip(offset).limit(limit)
        categories = await categories_cursor.to_list(length=limit)

        results = []
        for category in categories:
            category_id = category["id"] 
            book_count = await self.book_collection.count_documents({"category_ids": category_id})
            results.append(CategoryResponse(
                id=category_id,
                name=category["name"],
                description=category.get("description"),
                book_count=book_count,
                created_at=category["created_at"],
                updated_at=category["updated_at"]
            ))

        next_url = f"/categories/?limit={limit}&offset={offset + limit}" if offset + limit < total else None
        prev_url = f"/categories/?limit={limit}&offset={max(0, offset - limit)}" if offset > 0 else None

        return CategoriesResponse(
            count=total,
            next=next_url,
            previous=prev_url,
            results=results
        )

    async def retrieve_category(self, category_id: int) -> CategoryResponse:
        category = await self.collection.find_one({"id": category_id})
        if not category:
            raise HTTPException(status_code=404, detail="Category not found")

        book_count = await self.book_collection.count_documents({"category_ids": category_id})

        all_books_cursor = self.book_collection.find({"category_ids": category_id})
        books_with_ratings = []

        async for book in all_books_cursor:
            book_id = book["id"]
            author = None
            rating_sum = 0
            total_reviews = 0

            reviews_cursor = self.db.reviews.find({"book_id": book_id})
            async for review in reviews_cursor:
                rating_sum += review.get("rating", 0)
                total_reviews += 1

            avg_rating = round(rating_sum / total_reviews, 2) if total_reviews > 0 else 0

            if "author_id" in book and book["author_id"]:
                author_doc = await self.author_collection.find_one({"id": book["author_id"]})
                if author_doc:
                    author = AuthorSchema(id=author_doc["id"], name=author_doc["name"])

            books_with_ratings.append({
                "id": book_id,
                "title": book["title"],
                "average_rating": avg_rating,
                "author": author
            })

        top_books_sorted = sorted(books_with_ratings, key=lambda x: x["average_rating"], reverse=True)
        top_books = [TopBooksSchema(**b) for b in top_books_sorted[:2]]

        category_response = CategoryResponse(
            id=category["id"],
            name=category["name"],
            description=category.get("description"),
            book_count=book_count,
            created_at=category["created_at"],
            updated_at=category["updated_at"],
            top_books=top_books
        )
        return category_response

    async def create_category(self, category: CategoryCreate) -> CategoryResponse:
        name_clean = category.name.strip()
        existing = await self.collection.find_one({
            "name": {"$regex": f"^{name_clean}$", "$options": "i"}
        })
        if existing:
            raise HTTPException(status_code=400, detail="Category already exists")

        category_id = await self._generate_next_id()

        now = datetime.now(timezone.utc)
        category_data = {
            "id": category_id,
            "name": name_clean,
            "description": category.description,
            "book_count": 0, 
            "top_books": [],  
            "created_at": now,
            "updated_at": now
        }

        await self.collection.insert_one(category_data)

        return CategoryResponse(**category_data)


    async def update_category(self, category_id: int, category: CategoryUpdate) -> CategoryResponse:
        exists = await self.collection.find_one({"id": category_id})
        if not exists:
            raise HTTPException(status_code=404, detail="Category not found")

        update_data = category.model_dump(exclude_unset=True)
        update_data["updated_at"] = datetime.now(timezone.utc)

        await self.collection.update_one({"id": category_id}, {"$set": update_data})
        return await self.retrieve_category(category_id)
