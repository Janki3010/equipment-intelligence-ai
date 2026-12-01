from sqlalchemy.orm import Session

from app.repositories.search_repository import SearchRepository

class SearchService:
    def __init__(self):
        self.search_repository = SearchRepository()

    def search_documents(
            self,
            db: Session,
            query: str,
            limit: int = 5,
            equipment_id: int | None = None,
    ):
        results = self.search_repository.search_document_pages(
            db=db,
            query=query,
            limit=limit,
            equipment_id=equipment_id,
        )

        formatted_results = []

        for result in results:
            page = result["page"]

            formatted_results.append({
                "page_id": page.id,
                "document_id": page.document_id,
                "document_name": page.document.file_name,
                "page_number": page.page_number,
                "extracted_text": page.extracted_text,
                "highlight": result.get("highlight"),
                "score": float(result["score"]),
            })

        return {
            "query": query,
            "equipment_id": equipment_id,
            "total_results": len(formatted_results),
            "results": formatted_results,
        }

