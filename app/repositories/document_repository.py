from sqlalchemy.orm import Session

from app.models.document import Document, DocumentPage


class DocumentRepository:

    def create_document(
            self,
            db: Session,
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

        db.add(document)
        db.commit()
        db.refresh(document)

        return document

    def get_all_documents(
            self,
            db: Session,
            skip: int = 0,
            limit: int = 10,
    ):
        return (
            db.query(Document)
            .order_by(Document.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def count_documents(self, db: Session):
        return db.query(Document).count()

    def delete_document(self, db: Session, document: Document):
        db.delete(document)
        db.commit()

    def update_document_metadata(
            self,
            db: Session,
            document: Document,
            file_size: int,
            total_pages: int,
            extraction_status: str,
    ):
        document.file_size = file_size
        document.total_pages = total_pages
        document.extraction_status = extraction_status

        db.commit()
        db.refresh(document)

        return document

    def get_document_by_id(self, db: Session, document_id: int):
        return db.query(Document).filter(
            Document.id == document_id
        ).first()

    def get_all_document_pages(
            self,
            db: Session,
            skip: int = 0,
            limit: int = 10,
    ):
        return (
            db.query(DocumentPage)
            .order_by(DocumentPage.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_documents_by_equipment(
        self,
        db: Session,
        equipment_id: int,
    ):
        return db.query(Document).filter(
            Document.equipment_id == equipment_id
        ).all()

    def replace_document_pages(
            self,
            db: Session,
            document_id: int,
            pages: list[dict],
    ):
        """
        Replace existing extracted pages with new results.
        """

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

            return page_objects

        except Exception:
            db.rollback()
            raise

    def get_document_pages(
            self,
            db: Session,
            document_id: int,
    ):
        return (
            db.query(DocumentPage)
            .filter(DocumentPage.document_id == document_id)
            .order_by(DocumentPage.page_number)
            .all()
        )
