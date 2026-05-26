from datetime import datetime
from pydantic import BaseModel, Field
from app.models.faq import FAQCategory


class FAQCreate(BaseModel):
    question: str = Field(min_length=5, max_length=500)
    answer: str = Field(min_length=10)
    category: FAQCategory
    tags: str | None = None
    language: str = "en"


class FAQUpdate(BaseModel):
    question: str | None = Field(None, min_length=5, max_length=500)
    answer: str | None = Field(None, min_length=10)
    category: FAQCategory | None = None
    tags: str | None = None
    language: str | None = None
    is_active: bool | None = None


class FAQResponse(BaseModel):
    id: int
    question: str
    answer: str
    category: FAQCategory
    tags: str | None
    language: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
