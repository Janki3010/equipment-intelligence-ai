from app.database.database import get_db
from app.models.document import Document, DocumentPage
from app.repositories.base_repository import BaseRepository


class DocumentRepository(BaseRepository):

    def __init__(self):
        super().__init__(Document)

    def create_document(
        self,
        file_name: str,
        file_path: str,
        equipment_id: int,
        file_size: int,
        total_pages: int,
    ):
        document = Document(
            file_name=file_name,
            file_path=file_path,
            equipment_id=equipment_id,
            file_size=file_size,
            total_pages=total_pages,
            extraction_status="pending",
        )

        return self.save(document)

    def get_all_documents(
        self,
        skip: int = 0,
        limit: int = 10,
    ):
        return self.get_all(
            order_by=Document.id.desc(),
            limit=limit,
            offset=skip,
        )

    def count_documents(self):
        return self.get_count()

    def delete_document(self, document_id):
        return self.delete_by_id(document_id)

    def update_document_metadata(
        self,
        document: Document,
        file_size: int,
        total_pages: int,
        extraction_status: str,
    ):
        return self.update(
            document,
            {
                "file_size": file_size,
                "total_pages": total_pages,
                "extraction_status": extraction_status,
            },
        )

    def get_document_by_id(self, document_id: int):
        return self.get_by_id(document_id)

    def get_all_document_pages(
        self,
        skip: int = 0,
        limit: int = 10,
    ):
        return self.get_by_filters(
            filters={},
            model=DocumentPage,
            many=True,
            order_by=DocumentPage.id.desc(),
            limit=limit,
        )[skip:] if skip else self.get_by_filters(
            filters={},
            model=DocumentPage,
            many=True,
            order_by=DocumentPage.id.desc(),
            limit=limit,
        )

    def get_documents_by_equipment(
        self,
        equipment_id: int,
    ):
        return self.get_by_filters(
            filters={"equipment_id": equipment_id},
            many=True,
        )

    def replace_document_pages(
        self,
        document_id: int,
        pages: list[dict],
    ):
        with get_db() as db:
            try:
                db.query(DocumentPage).filter(
                    DocumentPage.document_id == document_id
                ).delete(synchronize_session=False)

                page_objects = [
                    DocumentPage(
                        document_id=document_id,
                        page_number=page["page_number"],
                        extracted_text=page["extracted_text"],
                    )
                    for page in pages
                ]

                db.add_all(page_objects)
                db.commit()

                for page in page_objects:
                    db.refresh(page)

                return page_objects

            except Exception:
                db.rollback()
                raise

    def get_document_pages(
        self,
        document_id: int,
    ):
        return self.get_by_filters(
            filters={"document_id": document_id},
            model=DocumentPage,
            many=True,
            order_by=DocumentPage.page_number.asc(),
        )
