from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.security import OAuth2PasswordBearer
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app.core.config import settings
from app.database.database import Base, engine
from app.middleware.auth_middleware import AuthMiddleware
from app.middleware.custom_openapi import CustomOpenAPI

from app.models.equipment import Equipment
from app.models.document import Document, DocumentPage
from app.router.authentication_router import auth_router
from app.router.conversation_router import conversation_router
from app.router.equipment import equipment_router
from app.router.document_router import document_router
from app.router.search_router import search_router
from app.router.answer_router import answer_router
from app.clients.elasticsearch_client import connect_elasticsearch, close_elasticsearch
from app.services.chat_index_service import ChatIndexService

chat_index_service = ChatIndexService()

limiter = Limiter(key_func=get_remote_address, default_limits=["10/seconds"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_elasticsearch()
    await chat_index_service.create_chat_index()
    print("Application startup completed.")
    yield
    await close_elasticsearch()
    print("Application shutdown completed.")

app = FastAPI(lifespan=lifespan)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

app.state.limiter = limiter

app.add_middleware(AuthMiddleware)

# Add SlowAPI middleware
app.add_middleware(SlowAPIMiddleware)
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# # Initialize our database tables when the application starts
# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     # Application startup
#     Base.metadata.create_all(bind=engine)
#
#     yield

app.include_router(auth_router)
app.include_router(equipment_router)
app.include_router(document_router)
app.include_router(search_router)
app.include_router(answer_router)
app.include_router(conversation_router)

custom_openapi = CustomOpenAPI(app)
app.openapi = custom_openapi.generate_openapi

@app.get("/")
def root():
    return {"message": "Equipment Intelligence AI is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)