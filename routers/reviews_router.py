from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorClient
from typing import List, Optional

from database import get_database
from services.reviews import ReviewService
from utils.depend import get_current_user
from models.pydantics.auth_model import TokenPayload
from models.db.reviews_db import Review
from models.pydantics.reviews_model import (
    ReviewCreate,
    ReviewUpdate,
    ReviewResponse,
    ReviewsResponse
)


review_router = APIRouter(prefix="/books/{book_id}/reviews", tags=["Reviews"])

@review_router.get("/", response_model=ReviewsResponse)
async def get_reviews(
    book_id: int,
    limit: int = Query(20, ge=1),
    offset: int = Query(0, ge=0),
    rating: Optional[int] = Query(None, ge=1, le=5),
    order_by: str = Query("newest", regex="^(newest|highest_rated)$"),
    db: AsyncIOMotorClient = Depends(get_database)
):
    service = ReviewService(db)
    return await service.retrieve_reviews(book_id=book_id, limit=limit, offset=offset, rating=rating, order_by=order_by)

@review_router.post("/", response_model=Review)
async def create_review(
    book_id: int,
    review: ReviewCreate,
    db: AsyncIOMotorClient = Depends(get_database),
    current_user: TokenPayload = Depends(get_current_user)
):
    user_id = current_user.user_id  
    service = ReviewService(db)
    return await service.create_review(book_id=book_id, user=current_user, review_data=review)


@review_router.get("/{review_id}", response_model=Review)
async def retrieve_review(book_id: int, review_id: int, db: AsyncIOMotorClient = Depends(get_database)):
    service = ReviewService(db)
    return await service.retrieve_review(book_id, review_id)


@review_router.put("/{review_id}", response_model=ReviewResponse)
async def update_review(
    book_id: int,
    review_id: int,
    review: ReviewUpdate,
    db: AsyncIOMotorClient = Depends(get_database),
    current_user: TokenPayload = Depends(get_current_user)
):
    
    user_id = current_user.user_id  
    service = ReviewService(db)
    return await service.update_review(book_id, review_id, user_id, review)
