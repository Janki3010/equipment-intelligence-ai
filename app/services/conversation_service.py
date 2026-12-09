from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.conversation_repository import ConversationRepository

class ConversationService:
    def __init__(self):
        self.conversation_repository = ConversationRepository()

    def create_new_conversation(
        self,
        user_id,
        title: str,
        equipment_id: int | None = None,
    ):

        return self.conversation_repository.create_conversation(
            user_id=user_id,
            title=title,
            equipment_id=equipment_id,
        )


    def list_conversations(
        self,
        user_id,
    ):

        return self.conversation_repository.get_user_conversations(
            user_id=user_id,
        )


    def validate_conversation(
        self,
        conversation_id: int,
        user_id,
    ):

        conversation = self.conversation_repository.get_conversation(
            conversation_id=conversation_id,
            user_id=user_id,
        )

        if conversation is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found.",
            )

        return conversation