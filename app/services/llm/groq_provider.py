from app.clients.groq_client import client
from app.core.config import settings
from app.services.llm.base import BaseLLMProvider


class GroqProvider(BaseLLMProvider):

    def generate(self, system_prompt, user_prompt):

        response = client.responses.create(
            model=settings.GROQ_MODEL,
            instructions=system_prompt,
            input=user_prompt,
        )

        return response.output_text