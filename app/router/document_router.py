from pathlib import Path
from uuid import uuid4

from fastapi_restful.cbv import cbv
from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status, Query,
)
from sqlalchemy.orm import Session
from pypdf import PdfReader

from app.database.database import get_db
from app.schemas.documents import DocumentResponse, DocumentListResponse
from app.services.document_service import DocumentService


document_router = APIRouter(prefix="/documents", tags=["Documents"], )

PROJECT_ROOT = Path(__file__).resolve().parents[2]
UPLOAD_DIR = PROJECT_ROOT / "storage" / "uploads"

MAX_UPLOAD_SIZE = 40 * 1024 * 1024  # 40 MB
CHUNK_SIZE = 1024 * 1024  # 1 MB

@cbv(document_router)
class DocumentRouter:
    def __init__(self):
        self.document_service = DocumentService()

    @document_router.post(
        "/upload/{equipment_id}",
        response_model=DocumentResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def upload_document(
            self,
            equipment_id: int,
            file: UploadFile = File(...),
            db: Session = Depends(get_db),
    ):
        equipment = self.document_service.get_equipment(
            db,
            equipment_id,
        )

        if not equipment:
            raise HTTPException(
                status_code=404,
                detail="Equipment not found",
            )

        if Path(file.filename or "").suffix.lower() != ".pdf":
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed",
            )

        unique_filename = f"{uuid4().hex}.pdf"

        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

        file_path = UPLOAD_DIR / unique_filename

        total_size = 0
        document = None

        try:
            with open(file_path, "wb") as output_file:

                first_chunk = file.file.read(CHUNK_SIZE)

                if not first_chunk.startswith(b"%PDF-"):
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid PDF file",
                    )

                total_size += len(first_chunk)

                if total_size > MAX_UPLOAD_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File size exceeds 40 MB",
                    )

                output_file.write(first_chunk)

                while True:
                    chunk = file.file.read(CHUNK_SIZE)

                    if not chunk:
                        break

                    total_size += len(chunk)

                    if total_size > MAX_UPLOAD_SIZE:
                        raise HTTPException(
                            status_code=413,
                            detail="File size exceeds 40 MB",
                        )

                    output_file.write(chunk)

            # Extract PDF page count
            try:
                reader = PdfReader(str(file_path), strict=True)

                if reader.is_encrypted:
                    raise HTTPException(
                        status_code=400,
                        detail="Encrypted PDF files are not supported",
                    )

                total_pages = len(reader.pages)

            except HTTPException:
                raise

            except Exception as exc:
                raise HTTPException(
                    status_code=400,
                    detail="Unable to read PDF file",
                ) from exc

            # Save document details in database
            document = self.document_service.create_document(
                db=db,
                file_name=file.filename or unique_filename,
                file_path=str(file_path),
                equipment_id=equipment_id,
                file_size=total_size,
                total_pages=total_pages,
            )

            return document

        except HTTPException:
            raise

        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail="Failed to upload document",
            ) from exc

        finally:
            if document is None:
                file_path.unlink(missing_ok=True)

    @document_router.get("/", response_model=DocumentListResponse)
    def list_documents(
            self,
            skip: int = Query(0, ge=0),
            limit: int = Query(10, ge=1, le=100),
            db: Session = Depends(get_db),
    ):
        return self.document_service.list_documents(
            db,
            skip,
            limit,
        )

    @document_router.get("/list-document-pages")
    def list_documents_pages(
            self,
            skip: int = Query(0, ge=0),
            limit: int = Query(10, ge=1, le=100),
            db: Session = Depends(get_db),
    ):
        return self.document_service.list_document_pages(
            db,
            skip,
            limit,
        )

    @document_router.get("/{document_id}", response_model=DocumentResponse)
    def get_document(
            self,
            document_id: int,
            db: Session = Depends(get_db),
    ):
        document = self.document_service.get_document_details(
            db,
            document_id,
        )

        if not document:
            raise HTTPException(
                status_code=404,
                detail="Document not found",
            )

        return document

    @document_router.delete("/{document_id}")
    def delete_document(self, document_id: int, db: Session = Depends(get_db)):
        return self.document_service.delete_document_by_id(db, document_id)

    @document_router.post("/{document_id}/extract")
    def extract_document(
            self,
            document_id: int,
            db: Session = Depends(get_db),
    ):
        document = self.document_service.get_document(
            db,
            document_id,
        )

        if not document:
            raise HTTPException(
                status_code=404,
                detail="Document not found",
            )

        try:
            result = self.document_service.extract_and_store_document(
                db,
                document_id,
            )

            return {
                "message": "PDF text extraction completed",
                "document_id": result["document_id"],
                "file_name": result["file_name"],
                "total_pages": result["total_pages"],
                "extracted_pages": result["extracted_pages"],
            }

        except ValueError as exc:
            raise HTTPException(
                status_code=422,
                detail=str(exc),
            ) from exc

    @document_router.get("/{document_id}/pages")
    def get_document_pages(
            self,
            document_id: int,
            db: Session = Depends(get_db),
    ):
        document = self.document_service.get_document(
            db,
            document_id,
        )

        if not document:
            raise HTTPException(
                status_code=404,
                detail="Document not found",
            )

        pages = self.document_service.get_document_pages(
            db,
            document_id,
        )

        return {
            "document_id": document_id,
            "total_pages": len(pages),
            "pages": [
                {
                    "id": page.id,
                    "page_number": page.page_number,
                    "extracted_text": page.extracted_text,
                }
                for page in pages
            ],
        }


