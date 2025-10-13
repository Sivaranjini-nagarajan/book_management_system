from typing import Optional, List
from datetime import date,datetime
from pydantic import Field, BaseModel

from models.pydantics.base_model import CreateUpdateSchema, RequestSchema, BaseSchema

class BookCreate(BaseModel):
    title: str = Field(..., examples=["A Long Way to Go"])
    description: Optional[str] = Field(None, examples=["This is a description about the book."])
    author_id: int
    category_ids: List[int]
    publication_date: Optional[datetime] = Field(None, examples=["2000-07-08"])
    page_count: Optional[int] = Field(None, examples=[123])
    language: Optional[str] = Field(None, examples=["English"])


class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, examples=["A Long Way to Go"])
    description: Optional[str] = Field(None, examples=["This is a description about the book."])
    author_id: Optional[int]
    category_ids: Optional[List[int]]
    publication_date: Optional[datetime] = Field(None, examples=["2000-07-08"])
    page_count: Optional[int] = Field(None, examples=[123])
    language: Optional[str] = Field(None, examples=["English"])

class AuthorInfo(BaseModel):
    id: int
    name: str

    class Config:
        extra = "ignore"  


class CategoryInfo(BaseModel):
    id: int
    name: str

    class Config:
        extra = "ignore"


class BookResponse(BaseModel):
    id: int
    title: str
    isbn: Optional[str] = None
    publication_date: Optional[date] = None
    description: Optional[str] = None
    page_count: Optional[int] = None
    language: Optional[str] = None
    author: Optional[AuthorInfo] = None 
    categories: Optional[List[CategoryInfo]] = []
    average_rating: float = 0.0
    created_at: datetime
    updated_at: datetime


class BooksResponse(BaseModel):
    count: int
    next: Optional[str] = None
    previous: Optional[str] = None
    results: List[BookResponse]


