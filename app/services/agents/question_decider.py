import json
import logging

from app.schemas.agent_state_schema import AgentDecision
from app.services.llm.llm_factory import get_llm_provider

logger = logging.getLogger(__name__)


class QuestionDecider:
    async def decide(
        self,
        question: str,
        conversation_context: str,
        provider: str,
    ) -> AgentDecision:

        llm = get_llm_provider(provider)

        system_prompt = """
        You are a Question Decider for an Equipment Intelligence AI.
        
        Your responsibility is to determine whether the user's
        question requires equipment knowledge retrieval.
        
        Return ONLY valid JSON:
        
        {
            "needs_search": true,
            "reason": "The question requires equipment information.",
            "normalized_question": "What is a compressor?"
        }
        
        Rules:
        
        1. Greetings and simple acknowledgements do not require search.
        2. Equipment technical questions require search.
        3. Maintenance, troubleshooting and repair questions require search.
        4. Follow-up questions that depend on previous equipment
           information require search.
        5. Do not answer the user's question.
        6. Do not invent missing equipment details.
        7. Return a standalone normalized question.
        """

        user_prompt = f"""
        Conversation history:
        {conversation_context}
        
        Current question:
        {question}
        """

        response = await llm.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )

        try:
            cleaned = response.strip()

            if cleaned.startswith("```"):
                cleaned = cleaned.replace("```json", "", 1)
                cleaned = cleaned.replace("```", "").strip()

            start = cleaned.find("{")
            end = cleaned.rfind("}")

            if start == -1 or end == -1:
                raise ValueError("Invalid JSON response")

            data = json.loads(cleaned[start:end + 1])

            return AgentDecision(
                needs_search=bool(data["needs_search"]),
                reason=str(data.get("reason", "")),
                normalized_question=str(
                    data.get("normalized_question") or question
                ),
            )

        except (ValueError, KeyError, TypeError, json.JSONDecodeError):
            logger.exception("Question Decider response parsing failed")

            return AgentDecision(
                needs_search=True,
                reason="Unable to classify question safely.",
                normalized_question=question,
            )