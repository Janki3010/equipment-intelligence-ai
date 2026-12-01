from fastapi_restful.cbv import cbv
from fastapi import APIRouter, Depends, HTTPException, Query
from app.database.database import get_db
from app.services.search_service import SearchService
from app.schemas.search import SearchResponse

from sqlalchemy.orm import Session

search_router = APIRouter(prefix="/search", tags=["Search"])

@cbv(search_router)
class SearchRouter:
    def __init__(self):
        self.search_service = SearchService()

    @search_router.get("/", response_model=SearchResponse)
    def search_pdf_documents(
            self,
            q: str = Query(
                ...,
                min_length=2,
                max_length=300,
            ),
            limit: int = Query(
                5,
                ge=1,
                le=20,
            ),
            equipment_id: int | None = Query(
                default=None,
                gt=0,
            ),
            db: Session = Depends(get_db),
    ):
        query = q.strip()

        if not query:
            raise HTTPException(
                status_code=422,
                detail="Search query cannot be empty",
            )

        return self.search_service.search_documents(
            db=db,
            query=query,
            limit=limit,
            equipment_id=equipment_id,
        )