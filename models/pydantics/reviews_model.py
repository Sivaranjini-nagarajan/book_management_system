from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field

class ReviewCreate(BaseModel):
    id :int
    rating: int
    title: str
    content: str

class ReviewUpdate(BaseModel):
    rating: Optional[float] = Field(..., ge=1, le=5, examples=["4.2"])
    content: Optional[str] = Field(None,examples=["This is the best Book"])

class UserInfo(BaseModel):
    id: int
    username: str

class ReviewResponse(BaseModel):
    id: int
    book_id: int
    user_id: int
    username: str
    rating: float
    title: str
    content: str
    created_at: datetime
    updated_at: datetime

class ReviewsResponse(BaseModel):
    count: int
    next: Optional[str]
    previous: Optional[str]
    results: List[ReviewResponse]