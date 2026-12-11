from datetime import datetime, timezone

from app.models.conversation import Conversation
from app.repositories.base_repository import BaseRepository


class ConversationRepository(BaseRepository):

    def __init__(self):
        super().__init__(Conversation)

    def create_conversation(
        self,
        user_id,
        title: str,
        equipment_id: int | None = None,
    ):
        conversation = Conversation(
            user_id=user_id,
            title=title[:255],
            equipment_id=equipment_id,
        )
        return self.save(conversation)

    def get_conversation(
        self,
        conversation_id: int,
        user_id,
    ):
        return self.get_by_filters(
            filters={
                "id": conversation_id,
                "user_id": user_id,
            }
        )

    def get_user_conversations(
        self,
        user_id,
        limit: int = 20,
    ):
        return self.get_by_filters(
            filters={
                "user_id": user_id,
                "is_archived": False,
            },
            many=True,
            limit=limit,
        )

    def update_conversation_timestamp(
        self,
        conversation_id,
    ):
        return self.update_by_id(
            conversation_id,
            {"updated_at": datetime.now(timezone.utc)},
        )

    def update_conversation_title(
        self,
        conversation_id,
        title: str,
    ):
        return self.update_by_id(
            conversation_id,
            {"title": title[:255]},
        )

    def update_conversation_summary(
            self,
            conversation_id,
            summary: str,
    ):
        return self.update_by_id(
            conversation_id,
            {"summary": summary, "summary_updated_at": datetime.now(timezone.utc)},
        )