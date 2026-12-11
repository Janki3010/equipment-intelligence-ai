from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ConversationCreate(BaseModel):
    title: str = Field(
        default="New Conversation",
        max_length=255,
    )

    equipment_id: int | None = None


class ConversationResponse(BaseModel):
    id: int
    title: str
    equipment_id: int | None
    is_archived: bool
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }


class ChatMessageRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=10000,
    )

    provider: Literal[
        "openai",
        "qwen",
        "claude",
        "gemini",
        "groq"
    ] = "openai"


class ChatMessageResponse(BaseModel):
    message_id: str
    role: Literal["user", "assistant"]
    content: str
    provider: str | None = None
    model: str | None = None
    created_at: datetime | str


class ChatResponse(BaseModel):
    conversation_id: int
    question: str
    answer: str
    provider: str
    model: str | None = None
    total_sources: int
    sources: list[dict] = Field(default_factory=list)


class ConversationHistoryResponse(BaseModel):
    conversation_id: int
    messages: list[ChatMessageResponse]