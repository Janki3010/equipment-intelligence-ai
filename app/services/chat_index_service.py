from app.clients.elasticsearch_client import (
    get_elasticsearch_client,
)

from app.core.config import settings

class ChatIndexService:
    async def create_chat_index(self):
        es = get_elasticsearch_client()

        index_name = settings.ELASTICSEARCH_CHAT_INDEX

        # Check whether index already exists
        exists = await es.indices.exists(
            index=index_name
        )

        if exists:
            print(f"Chat index already exists: {index_name}")
            return

        mappings = {
            "properties": {
                "message_id": {
                    "type": "keyword"
                },
                "conversation_id": {
                    "type": "keyword"
                },
                "user_id": {
                    "type": "keyword"
                },
                "equipment_id": {
                    "type": "integer"
                },
                "role": {
                    "type": "keyword"
                },
                "content": {
                    "type": "text"
                },
                "provider": {
                    "type": "keyword"
                },
                "model": {
                    "type": "keyword"
                },
                "created_at": {
                    "type": "date"
                }
            }
        }

        await es.indices.create(
            index=index_name,
            mappings=mappings,
        )

        print(f"Created chat index: {index_name}")