from app.clients.qwen_client import get_qwen_client
from app.core.config import settings
from app.services.llm.base import BaseLLMProvider


class QwenProvider(BaseLLMProvider):

    def generate(self, system_prompt, user_prompt):

        client = get_qwen_client()

        response = client.responses.create(
            model=settings.QWEN_MODEL,
            instructions=system_prompt,
            input=user_prompt,
        )

        return response.output_text