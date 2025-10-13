from datetime import date,datetime,timezone
from typing import List, Optional
from pydantic import BaseModel, Field

class Book(BaseModel):
    id: int
    title: str
    publication_date: Optional[date] = Field(None)  
    description: Optional[str] = Field(None)
    page_count: Optional[int] =Field(None)
    language: Optional[str] = Field(None)
    author_id: int
    category_ids: List[int]
    created_at: datetime = Field(default_factory=lambda:datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda:datetime.now(timezone.utc))

