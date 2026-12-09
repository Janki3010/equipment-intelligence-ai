from sqlalchemy import func, select
from sqlalchemy.orm import joinedload

from app.database.database import get_db
from app.models.document import Document, DocumentPage


class SearchRepository:

    def search_document_pages(
        self,
        query: str,
        limit: int = 5,
        equipment_id: int | None = None,
    ):
        search_query = func.websearch_to_tsquery(
            "english",
            query,
        )

        rank = func.ts_rank_cd(
            DocumentPage.search_vector,
            search_query,
        ).label("score")

        highlight = func.ts_headline(
            "english",
            DocumentPage.extracted_text,
            search_query,
            "StartSel=<mark>, StopSel=</mark>, "
            "MaxWords=35, MinWords=15",
        ).label("highlight")

        statement = (
            select(DocumentPage, rank, highlight)
            .options(joinedload(DocumentPage.document))
            .join(
                Document,
                DocumentPage.document_id == Document.id,
            )
            .where(
                DocumentPage.search_vector.op("@@")(search_query)
            )
        )

        if equipment_id is not None:
            statement = statement.where(
                Document.equipment_id == equipment_id
            )

        statement = (
            statement
            .order_by(rank.desc())
            .limit(limit)
        )

        with get_db() as db:
            results = db.execute(statement).all()

            return [
                {
                    "page": page,
                    "score": float(score),
                    "highlight": headline,
                }
                for page, score, headline in results
            ]
