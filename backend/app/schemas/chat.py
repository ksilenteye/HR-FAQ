from datetime import datetime
from pydantic import BaseModel, Field


class ChatMessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: int | None = None
    language: str = Field(default="en", pattern="^(en|hi)$")


class ChatMessageResponse(BaseModel):
    id: int
    role: str
    content: str
    sources: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class ChatSessionResponse(BaseModel):
    id: int
    title: str
    language: str
    created_at: datetime
    updated_at: datetime
    messages: list[ChatMessageResponse] = []

    class Config:
        from_attributes = True


class ChatReplyResponse(BaseModel):
    session_id: int
    message: ChatMessageResponse
    reply: ChatMessageResponse
    sources: list[dict] = []
