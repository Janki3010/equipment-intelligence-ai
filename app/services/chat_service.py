from fastapi import HTTPException
from sqlalchemy.orm import Session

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


        search_results = self.search_service.search_documents(
            query=question,
            limit=2,
            equipment_id=conversation.equipment_id,
        )
        print(f"search_results: {search_results}")

        context_parts = []

        sources = []

        for index, result in enumerate(search_results["results"], start=1):
            print(f"result: {result}")
            context_parts.append(
                f"[S{index}]\n{result.get('extracted_text')}"
            )

            sources.append({
                "source_id": f"S{index}",
                "document_id": result.get('document_id'),
                "page_number": result.get('page_number'),
            })

        pdf_context = "\n\n".join(context_parts)
        print(f"pdf_context: {pdf_context}")

        # history = await self.chat_message_repository.get_messages(
        #     conversation_id=conversation_id,
        #     user_id=user_id,
        #     limit=10,
        # )

        # history = history[:-1]

        # conversation_context = "\n".join(
        #     f"{message['role']}: {message['content']}"
        #     for message in history
        # )

        recent_messages = await self.chat_message_repository.get_recent_messages(
            conversation_id=conversation_id,
            user_id=user_id,
            limit=10,
        )

        conversation_context = self.context_manager.build_context(
            conversation=conversation,
            recent_messages=recent_messages,
        )

        system_prompt = """
        You are an Equipment Intelligence AI assistant.
    
        Answer questions using the provided equipment
        knowledge whenever relevant.
    
        Rules:
        1. Do not invent technical facts.
        2. If evidence is insufficient, say so.
        3. Use conversation history to understand follow-up questions.
        4. Cite PDF evidence using [S1], [S2], etc.
        5. Distinguish retrieved evidence from general knowledge.
        """

        user_prompt = f"""
        Conversation memory:

        {conversation_context}

        Retrieved equipment knowledge:

        <context>
        {pdf_context}
        </context>

        Current question:

        {question}

        Provide a clear and accurate answer.
        Use conversation memory to understand follow-up questions.
        Cite supporting PDF sources when available.
        """
        
        print(f"user_prompt: {user_prompt}")
        llm = get_llm_provider(provider)

        answer = llm.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )
        print(f"Answer: {answer}")

        await self.chat_message_repository.save_message(
            conversation_id=conversation_id,
            user_id=user_id,
            equipment_id=conversation.equipment_id,
            role="assistant",
            content=answer,
            provider=provider,
            model=getattr(llm, "model", None),
        )

        self.conversation_repository.update_conversation_timestamp(conversation_id)

        return {
            "conversation_id": conversation_id,
            "question": question,
            "answer": answer,
            "provider": provider,
            "model": getattr(llm, "model", None),
            "total_sources": len(sources),
            "sources": sources,
        }