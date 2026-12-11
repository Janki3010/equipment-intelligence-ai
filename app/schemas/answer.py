from typing import Literal

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=1000,
    )

    equipment_id: int | None = Field(
        default=None,
        gt=0,
    )

    provider: Literal["openai", "qwen", "claude", "gemini", "groq"] = "openai"


class AnswerSource(BaseModel):
    source_id: str
    document_id: int
    document_name: str
    page_id: int
    page_number: int
    relevance_score: float


class AskResponse(BaseModel):
    question: str
    answer: str
    model: str
    total_sources: int
    sources: list[AnswerSource]
