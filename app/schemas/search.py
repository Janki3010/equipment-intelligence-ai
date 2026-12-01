from pydantic import BaseModel, ConfigDict

class SearchResult(BaseModel):
    page_id: int
    document_id: int
    document_name: str
    page_number: int
    extracted_text: str | None = None
    highlight: str | None = None
    score: float

    model_config = ConfigDict(from_attributes=True)


class SearchResponse(BaseModel):
    query: str
    equipment_id: int | None = None
    total_results: int
    results: list[SearchResult]
