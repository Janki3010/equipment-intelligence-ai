from pydantic import BaseModel, Field


class KnowledgeSource(BaseModel):
    source_type: str
    title: str | None = None
    reference: str | None = None
    page_number: int | None = None


class SearchAgentResponse(BaseModel):
    question: str
    knowledge_notes: str
    pdf_relevant: bool
    web_search_used: bool
    search_count: int = Field(ge=0, le=3)
    sources: list[KnowledgeSource] = []