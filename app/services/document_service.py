from pathlib import Path

from sqlalchemy.orm import Session

from app.repositories.document_repository import DocumentRepository
from app.repositories.equipment_repository import EquipmentRepository
from app.utils.pdf_extractor import extract_pdf_pages

class DocumentService:
    def __init__(self):
        self.document_repository = DocumentRepository()
        self.equipment_repository = EquipmentRepository()

    def get_equipment(self, db: Session, equipment_id: int):
        return self.equipment_repository.get_equipment_by_id(
            db,
            equipment_id,
        )

    def create_document(
            self,
            db: Session,
            file_name: str,
            file_path: str,
            equipment_id: int,
            file_size: int,
            total_pages: int,
    ):
        return self.document_repository.create_document(
            db=db,
            file_name=file_name,
            file_path=file_path,
            equipment_id=equipment_id,
            file_size=file_size,
            total_pages=total_pages,
        )

    def list_documents(
            self,
            db: Session,
            skip: int = 0,
            limit: int = 10,
    ):
        documents = self.document_repository.get_all_documents(
            db,
            skip,
            limit,
        )

        total = self.document_repository.count_documents(db)

        return {
            "total": total,
            "documents": documents,
        }

    def get_document_details(
            self,
            db: Session,
            document_id: int,
    ):
        return self.document_repository.get_document_by_id(
            db,
            document_id,
        )

    def delete_document_by_id(
            self,
            db: Session,
            document_id: int,
    ):
        document = self.document_repository.get_document_by_id(
            db,
            document_id,
        )

        if not document:
            return None

        file_path = Path(document.file_path)

        self.document_repository.delete_document(db, document)

        try:
            file_path.unlink(missing_ok=True)
        except OSError:
            pass

        return document_id

    def get_document(self, db: Session, document_id: int):
        return self.document_repository.get_document_by_id(
            db,
            document_id,
        )

    def list_document_pages(
            self,
            db: Session,
            skip: int = 0,
            limit: int = 10,
    ):
        documents = self.document_repository.get_all_document_pages(
            db,
            skip,
            limit,
        )

        return documents

    def get_equipment_documents(
        self,
        db: Session,
        equipment_id: int,
    ):
        return self.document_repository.get_documents_by_equipment(
            db,
            equipment_id,
        )

    def extract_and_store_document(
            self,
            db: Session,
            document_id: int,
    ):
        document = self.document_repository.get_document_by_id(
            db,
            document_id,
        )

        if not document:
            return None

        extraction_result = extract_pdf_pages(
            document.file_path
        )

        stored_pages = self.document_repository.replace_document_pages(
            db=db,
            document_id=document_id,
            pages=extraction_result["pages"],
        )

        return {
            "document_id": document_id,
            "file_name": document.file_name,
            "total_pages": extraction_result["total_pages"],
            "extracted_pages": len(stored_pages),
            "pages": stored_pages,
        }

    def get_document_pages(self, db: Session, document_id: int):
        return self.document_repository.get_document_pages(
            db,
            document_id,
        )
