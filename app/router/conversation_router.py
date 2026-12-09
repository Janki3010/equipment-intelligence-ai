from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
    Request
)
from fastapi_restful.cbv import cbv
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.conversation_schema import (
    ConversationCreate,
    ConversationResponse,
    ChatMessageRequest,
    ChatResponse,
    ConversationHistoryResponse,
)
from app.services.conversation_service import ConversationService
from app.services.chat_service import ChatService
from app.repositories.chat_message_repository import ChatMessageRepository

conversation_router = APIRouter(prefix="/conversations", tags=["Conversations"],)

@cbv(conversation_router)
class ConversationRouter:
    def __init__(self):
        self.conversation_service = ConversationService()
        self.chat_service = ChatService()
        self.chat_message_service = ChatMessageRepository()
        self.chat_message_repository = ChatMessageRepository()

    @conversation_router.post(
        "/",
        response_model=ConversationResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def create_conversation_api(
            self,
            request: ConversationCreate,
            req: Request,
    ):
        user_data = getattr(req.state, "user", None)

        if not user_data:
            raise HTTPException(status_code=401, detail="Invalid authentication token")

        conversation = self.conversation_service.create_new_conversation(
            user_id=user_data.get("user_id"),
            title=request.title,
            equipment_id=request.equipment_id,
        )

        return conversation

    @conversation_router.get(
        "/",
        response_model=list[ConversationResponse],
    )
    def list_conversations_api(
            self,
            req: Request,
    ):
        user_data = getattr(req.state, "user", None)
        print(f"user_data: {user_data.get("user_id")}")

        if not user_data:
            raise HTTPException(status_code=401, detail="Invalid authentication token")

        return self.conversation_service.list_conversations(
            user_id=user_data.get("user_id"),
        )

    @conversation_router.post(
        "/{conversation_id}/messages",
        response_model=ChatResponse,
    )
    async def send_message_api(
            self,
            conversation_id: int,
            request: ChatMessageRequest,
            req: Request,
    ):
        user_data = getattr(req.state, "user", None)

        if not user_data:
            raise HTTPException(status_code=401, detail="Invalid authentication token")

        return await self.chat_service.process_chat_message(
            conversation_id=conversation_id,
            user_id=user_data.get("user_id"),
            question=request.question,
            provider=request.provider,
        )

    @conversation_router.get(
        "/{conversation_id}/messages",
        response_model=ConversationHistoryResponse,
    )
    async def get_conversation_history_api(
            self,
            conversation_id: int,
            req: Request,
            limit: int = Query(default=50, ge=1, le=100),
            offset: int = Query(default=0, ge=0),
    ):
        user_data = getattr(req.state, "user", None)
        user_id = user_data.get("user_id")
        if not user_data:
            raise HTTPException(status_code=401, detail="Invalid authentication token")

        self.conversation_service.validate_conversation(
            conversation_id=conversation_id,
            user_id=user_id,
        )

        messages = await self.chat_message_repository.get_messages(
            conversation_id=conversation_id,
            user_id=user_id,
            limit=limit,
            offset=offset,
        )

        return {
            "conversation_id": conversation_id,
            "messages": messages,
        }

    @conversation_router.get(
        "/{conversation_id}",
        response_model=ConversationResponse,
    )
    def get_conversation_api(
            self,
            conversation_id: int,
            req: Request,
    ):
        user_data = getattr(req.state, "user", None)
        if not user_data:
            raise HTTPException(status_code=401, detail="Invalid authentication token")

        return self.conversation_service.validate_conversation(
            conversation_id=conversation_id,
            user_id=user_data.get("user_id"),
        )