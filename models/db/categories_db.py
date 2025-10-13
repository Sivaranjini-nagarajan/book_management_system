from pydantic import BaseModel,Field
from datetime import datetime,timezone
from typing import Optional

class Category(BaseModel):
    id: int
    name : str = Field(...)
    description: Optional[str] = None
    book_count: int = Field(0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at : datetime = Field(default_factory=lambda:datetime.now(timezone.utc))