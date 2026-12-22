from typing import Any, Literal

from pydantic import BaseModel, Field


class AgentDecision(BaseModel):
    needs_search: bool
    reason: str
    normalized_question: str


class AgentState(BaseModel):
    question: str
    normalized_question: str | None = None

    conversation_context: str = ""
    equipment_id: int | None = None
    provider: str = "openai"

    needs_search: bool = False
    decision_reason: str = ""

    knowledge_notes: str = ""

    search_count: int = 0
    web_search_used: bool = False
    pdf_relevant: bool = False

    sources: list[dict[str, Any]] = Field(
        default_factory=list
    )

    status: Literal[
        "initialized",
        "decided",
        "searching",
        "completed",
        "failed",
    ] = "initialized"

    final_answer: str | None = None
    error: str | None = None