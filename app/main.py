from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.core.config import settings
from app.database.database import Base, engine

from app.models.equipment import Equipment
from app.models.document import Document, DocumentPage

from app.router.equipment import equipment_router
from app.router.document_router import document_router
from app.router.search_router import search_router
from app.router.answer_router import answer_router

app = FastAPI(title=settings.APP_NAME)

# # Initialize our database tables when the application starts
# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     # Application startup
#     Base.metadata.create_all(bind=engine)
#
#     yield

app.include_router(equipment_router)
app.include_router(document_router)
app.include_router(search_router)
app.include_router(answer_router)

@app.get("/")
def root():
    return {"message": "Equipment Intelligence AI is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)