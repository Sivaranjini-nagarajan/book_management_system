from pydantic import BaseModel,Field
from typing import Optional,List
from datetime import datetime,timezone

from models.pydantics.base_model import CreateUpdateSchema,BaseSchema


class CreateAuthor(BaseModel):
    id: int = Field(..., example=789)
    name: str = Field(..., example="J.R.R. Tolkien")
    biography: Optional[str] = Field(None, example="John Ronald Reuel Tolkien was an English writer, poet, philologist, and academic.")
    birth_date: Optional[str] = Field(None, example="1892-01-03")
    death_date: Optional[str] = Field(None, example="1973-09-02")
    country: Optional[str] = Field(None, example="United Kingdom")
    book_count: int = Field(0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UpdateAuthor(BaseModel):
    name: str = Field(..., example="J.R.R. Tolkien")
    biography: Optional[str] = Field(None, example="John Ronald Reuel Tolkien was an English writer, poet, philologist, and academic.")
    birth_date: Optional[str] = Field(None, example="1892-01-03")
    death_date: Optional[str] = Field(None, example="1973-09-02")
    country: Optional[str] = Field(None, example="United Kingdom")

class AuthorResponse(BaseModel):
    id: int
    name: str
    biography: Optional[str] = None
    birth_date: Optional[str] = None
    death_date: Optional[str] = None
    country: Optional[str] = None
    book_count: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
 
class AuthorsResponse(BaseModel):
    count: int
    next: Optional[str] = None
    previous: Optional[str] = None
    results: List[AuthorResponse] = Field(default_factory=list)