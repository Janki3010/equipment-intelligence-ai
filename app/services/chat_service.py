from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.services.agents.agent_orchestrator import AgentOrchestrator
from app.services.agents.search_agent import SearchAgent
from app.services.context_manager import ContextManager
from app.services.conversation_service import ConversationService
from app.services.llm.llm_factory import get_llm_provider
from app.repositories.chat_message_repository import ChatMessageRepository
from app.repositories.conversation_repository import ConversationRepository
from app.services.search_service import SearchService


class ChatService:
    def __init__(self):
        self.search_service = SearchService()
        self.conversation_service = ConversationService()
        self.conversation_repository = ConversationRepository()
        self.chat_message_repository = ChatMessageRepository()
        self.context_manager = ContextManager()
        self.search_agent = SearchAgent(
            search_service=self.search_service,
        )
        self.agent_orchestrator = AgentOrchestrator(
            search_agent=self.search_agent,
        )

    async def process_chat_message(
            self,
            conversation_id: int,
            user_id: int,
            question: str,
            provider: str,
    ):
        conversation = self.conversation_service.validate_conversation(
            conversation_id=conversation_id,
            user_id=user_id,
        )

        await self.chat_message_repository.save_message(
            conversation_id=conversation_id,
            user_id=user_id,
            equipment_id=conversation.equipment_id,
            role="user",
            content=question,
        )

        previous_messages = await self.chat_message_repository.get_messages(
            conversation_id=conversation_id,
            user_id=user_id,
            limit=2,
        )

        if len(previous_messages) == 1:
            self.conversation_repository.update_conversation_title(
                conversation_id=conversation_id,
                title=question[:255],
            )

        recent_messages = await self.chat_message_repository.get_recent_messages(
            conversation_id=conversation_id,
            user_id=user_id,
            limit=10,
        )

        if recent_messages:
            last_message = recent_messages[-1]

            if (
                    last_message.get("role") == "user"
                    and last_message.get("content") == question
            ):
                recent_messages = recent_messages[:-1]

        conversation_context = self.context_manager.build_context(
            conversation=conversation,
            recent_messages=recent_messages,
        )

        agent_state = await self.agent_orchestrator.run(
            question=question,
            conversation_context=conversation_context,
            equipment_id=conversation.equipment_id,
            provider=provider,
        )

        answer = agent_state.final_answer

        await self.chat_message_repository.save_message(
            conversation_id=conversation_id,
            user_id=user_id,
            equipment_id=conversation.equipment_id,
            role="assistant",
            content=str(answer),
            provider=provider,
            model=getattr(
                get_llm_provider(provider),
                "model",
                None,
            ),
        )

        self.conversation_repository.update_conversation_timestamp(
            conversation_id
        )

        return {
            "conversation_id": conversation_id,
            "question": question,
            "answer": answer,
            "provider": provider,
            "total_sources": len(agent_state.sources),
            "sources": agent_state.sources,
            "search_metadata": {
                "needs_search": agent_state.needs_search,
                "search_count": agent_state.search_count,
                "web_search_used": agent_state.web_search_used,
                "pdf_relevant": agent_state.pdf_relevant,
            },
        }