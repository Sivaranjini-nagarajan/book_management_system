from typing import Optional,List
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from models.pydantics.base_model import CreateSchema, RequestSchema,AuthorSchema

class TopBooksSchema(BaseModel):
    id: int
    title: str
    average_rating: float
    author: Optional[AuthorSchema] = None


class CategoryCreate(RequestSchema):
    name: str = Field(..., example="Fiction")
    description: Optional[str] = Field(None, example="Long Way to Go")


class CategoryUpdate(RequestSchema):
    name: Optional[str] = Field(None, example="Fiction")
    description: Optional[str] = Field(None, example="Long Way to Go")
    
class CategoryResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    book_count: int
    top_books:Optional[List[TopBooksSchema]]=None
    created_at: Optional[datetime]
    updated_at: Optional[datetime]


class CategoriesResponse(BaseModel):
    count: int
    next: Optional[str] = None
    previous: Optional[str] = None
    results: List[CategoryResponse]

class CategoryUpdateResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    book_count: int
    created_at: Optional[datetime]
    updated_at: Optional[datetime]


