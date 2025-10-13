from bson import ObjectId
from fastapi import HTTPException
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorClient

from models.pydantics.books_model import (
    BookCreate, BookUpdate, BookResponse, BaseSchema, BooksResponse
)

class BookService:

    def __init__(self, db: AsyncIOMotorClient):
        self.db = db
        self.collection = self.db.books
        self.authors_collection = self.db.author
        self.category_collection = self.db.category
        self.review_collection = self.db.reviews

    async def create_book(self, book: BookCreate) -> BookResponse:
        author = await self.authors_collection.find_one({'id': book.author_id})
        if not author:
            raise HTTPException(status_code=404, detail="Author not found")

        category_ids = []
        for cat_id in book.category_ids:
            category = await self.category_collection.find_one({'id': cat_id})
            if not category:
                raise HTTPException(status_code=404, detail=f"Category '{cat_id}' not found.")
            category_ids.append(category['id'])

        last_book = await self.collection.find_one(
            {"id": {"$exists": True}},
            sort=[("id", -1)]
        )
        new_id = last_book["id"] + 1 if last_book else 1

        now = datetime.now(timezone.utc)

        book_data = {
            "id": new_id,
            "title": book.title,
            "description": book.description,
            "author_id": author['id'],
            "category_ids": category_ids,
            "publication_date": book.publication_date,
            "page_count": book.page_count,
            "language": book.language,
            "created_at": now,
            "updated_at": now,
        }

        await self.collection.insert_one(book_data)

        for cat_id in category_ids:
            await self.category_collection.update_one(
                {"id": cat_id}, {"$inc": {"book_count": 1}}
            )

        return BookResponse(**book_data)

    async def retrieve_books(
            self,
            limit: int = 20,
            offset: int = 0,
            author_id: Optional[int] = None,
            category_id: Optional[int] = None
        ) -> BooksResponse:
            query = {}
            if author_id is not None:
                query["author_id"] = author_id
            if category_id is not None:
                query["category_ids"] = category_id

            total_count = await self.collection.count_documents(query)

            cursor = self.collection.find(query).skip(offset).limit(limit)
            books_list = await cursor.to_list(length=limit)

            results = []

            for book in books_list:

                author_doc = await self.authors_collection.find_one({"id": book["author_id"]})
                book["author"] = (
                    {"id": 0, "name": "Unknown"}
                    if not author_doc
                    else {"id": author_doc["id"], "name": author_doc["name"]}
                )

                categories_cursor = self.category_collection.find(
                    {"id": {"$in": book.get("category_ids", [])}}
                )
                categories_docs = await categories_cursor.to_list(None)
                book["categories"] = [
                    {"id": c["id"], "name": c["name"]}
                    for c in categories_docs
                ] if categories_docs else []

                book.setdefault("average_rating", 0.0)
                book.setdefault("created_at", datetime.utcnow())
                book.setdefault("updated_at", datetime.utcnow())

                results.append(BookResponse(**book))

            next_url = None
            prev_url = None
            if offset + limit < total_count:
                next_url = f"/books/?limit={limit}&offset={offset+limit}"
                if author_id:
                    next_url += f"&author_id={author_id}"
                if category_id:
                    next_url += f"&category_id={category_id}"

            if offset > 0:
                prev_offset = max(0, offset - limit)
                prev_url = f"/books/?limit={limit}&offset={prev_offset}"
                if author_id:
                    prev_url += f"&author_id={author_id}"
                if category_id:
                    prev_url += f"&category_id={category_id}"

            return BooksResponse(
                count=total_count,
                next=next_url,
                previous=prev_url,
                results=results
            )

    async def retrieve_book(self, book_id: int) -> BookResponse:
        book = await self.collection.find_one({'id': book_id})
        if not book:
            raise HTTPException(status_code=404, detail="Book not found")
        return BookResponse(**await self.__enrich_book(book))

    async def update_book(self, book_id: int, book: BookUpdate) -> BookResponse:
        book_doc = await self.collection.find_one({'id':book_id})
        if not book_doc:
            raise HTTPException(status_code=404, detail="Book not found")

        update_data = {k: v for k, v in book.model_dump(exclude_unset=True).items()}
        old_category_ids = book_doc.get("category_ids", [])
        new_category_ids = old_category_ids

        if 'category_ids' in update_data:
            new_category_ids = []
            for cat_id in update_data['category_ids']:
                category = await self.category_collection.find_one({'id': cat_id})
                if not category:
                    raise HTTPException(status_code=404, detail=f"Category '{cat_id}' not found.")
                new_category_ids.append(category['id'])
            update_data['category_ids'] = new_category_ids

        update_data["updated_at"] = datetime.now(timezone.utc)
        await self.collection.update_one({'id': book_id}, {'$set': update_data})

        affected_categories = list(set(old_category_ids + new_category_ids))
        await self._update_category_book_counts(affected_categories)

        return await self.retrieve_book(book_id)

    async def _update_category_book_counts(self, category_ids: List[int]):
        for cat_id in category_ids:
            count = await self.collection.count_documents({"category_ids": cat_id})
            await self.category_collection.update_one(
                {"id": cat_id},
                {"$set": {"book_count": count}}
            )

    async def __get_review_summary(self, book_id: int) -> Dict[int, Any]:
        cursor = self.review_collection.find({'book_id': book_id})
        total, rating_sum = 0, 0
        async for review in cursor:
            total += 1
            rating_sum += review.get('rating', 0)
        avg = round(rating_sum / total, 2) if total else 0
        return {'average_rating': avg, 'total_reviews': total}

    async def __enrich_book(self, book: dict) -> dict:
        book_id = book.get("id")

        categories = []
        for cat_id in book.get("category_ids", []):
            category = await self.category_collection.find_one({'id': cat_id})
            if category:
                categories.append({
                    "id": category["id"],
                    "name": category["name"]
                })

        book["categories"] = categories

        review_summary = await self.__get_review_summary(book_id)
        book.update(review_summary)

        return book

