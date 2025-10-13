from pydantic import BaseModel, EmailStr, Field
from datetime import datetime, timezone
from typing import Optional

class User(BaseModel):
    id: int
    username: str = Field(...)
    email: EmailStr = Field(...)
    password: str = Field(..., min_length=6) 
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    review_count: int = Field(default=0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
