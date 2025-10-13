from bson import ObjectId
from datetime import datetime,timezone
from pydantic import BaseModel, Field

class Review(BaseModel):
    book_id: int
    user_id: int
    rating: float = Field(...)  
    content: str = Field(None)
    created_at: datetime = Field(default_factory=datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=datetime.now(timezone.utc))

    class Config:
        arbitrary_types_allowed = True