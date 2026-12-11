from datetime import datetime, timezone
from uuid import uuid4

from app.clients.elasticsearch_client import (
    get_elasticsearch_client,
)

from app.core.config import settings

class ChatMessageRepository:
    async def save_message(
        self,
        conversation_id: int,
        user_id: int,
        equipment_id: int | None,
        role: str,
        content: str,
        provider: str | None = None,
        model: str | None = None,
    ):
        es = get_elasticsearch_client()

        message_id = str(uuid4())

        message = {
            "message_id": message_id,
            "conversation_id": str(conversation_id),
            "user_id": str(user_id),
            "equipment_id": equipment_id,
            "role": role,
            "content": content,
            "provider": provider,
            "model": model,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        response = await es.index(
            index=settings.ELASTICSEARCH_CHAT_INDEX,
            id=message_id,
            document=message,
        )

        return {
            **message,
            "message_id": response["_id"],
        }

    async def get_messages(
            self,
            conversation_id: int,
            user_id: int,
            limit: int = 50,
            offset: int = 0,
    ):
        print(f"user_id: {user_id}")
        es = get_elasticsearch_client()

        response = await es.search(
            index=settings.ELASTICSEARCH_CHAT_INDEX,
            query={
                "bool": {
                    "filter": [
                        {"term": {"conversation_id": conversation_id}},
                        {"term": {"user_id": user_id}},
                    ]
                }
            },
            sort=[
                {"created_at": {"order": "asc"}},
                {"message_id": {"order": "desc"}},
            ],
            from_=offset,
            size=limit,
        )

        return [
            hit["_source"]
            for hit in response["hits"]["hits"]
        ]

    async def search_messages(
        self,
        conversation_id: int,
        user_id: int,
        search_text: str,
        limit: int = 10,
    ):
        es = get_elasticsearch_client()

        response = await es.search(
            index=settings.ELASTICSEARCH_CHAT_INDEX,
            query={
                "bool": {
                    "must": [
                        {
                            "match": {
                                "content": search_text
                            }
                        }
                    ],
                    "filter": [
                        {
                            "term": {
                                "conversation_id": str(conversation_id)
                            }
                        },
                        {
                            "term": {
                                "user_id": str(user_id)
                            }
                        },
                    ],
                }
            },
            sort=[
                {"_score": {"order": "desc"}},
                {"created_at": {"order": "desc"}},
            ],
            size=limit,
        )

        return [
            {
                **hit["_source"],
                "score": hit["_score"],
            }
            for hit in response["hits"]["hits"]
        ]

    async def get_recent_messages(
            self,
            conversation_id: int,
            user_id: int,
            limit: int = 10,
    ):
        client = get_elasticsearch_client()

        response = await client.search(
            index=settings.ELASTICSEARCH_CHAT_INDEX,
            query={
                "bool": {
                    "filter": [
                        {"term": {"conversation_id": conversation_id}},
                        {"term": {"user_id": user_id}},
                    ]
                }
            },
            sort=[
                {"created_at": {"order": "desc"}},
                {"message_id": {"order": "desc"}},
            ],
            size=limit,
        )

        messages = [
            hit["_source"]
            for hit in response["hits"]["hits"]
        ]

        # Return messages in chronological order.
        return list(reversed(messages))