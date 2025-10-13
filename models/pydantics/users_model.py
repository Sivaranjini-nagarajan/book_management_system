from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr
from models.pydantics.base_model import UserBase

class UserLogin(BaseModel):
    username: str
    password: str

class UserCreate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None

class RecentReview(BaseModel):
    id: int
    book: dict
    rating: int
    created_at: datetime

class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    review_count: int                    
    recent_reviews: Optional[List[RecentReview]] = [] 
    created_at: datetime
    updated_at: datetime

class UsersResponse(BaseModel):
    count: int
    next: Optional[str] = None
    previous: Optional[str] = None
    results: List[UserResponse] = []