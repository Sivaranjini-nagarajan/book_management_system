from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class Author(BaseModel):
    id: int
    name: str
    biography: Optional[str] = None
    birth_date: Optional[str] = None
    death_date: Optional[str] = None
    country: Optional[str] = None
    book_count: int = 0
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()
