from app.clients.claude_client import get_claude_client
from app.core.config import settings
from app.services.llm.base import BaseLLMProvider


class ClaudeProvider(BaseLLMProvider):

    def generate(self, system_prompt, user_prompt):

        client = get_claude_client()

        response = client.messages.create(
            model=settings.CLAUDE_MODEL,
            max_tokens=4096,
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": user_prompt,
                }
            ],
        )

        return "\n".join(
            block.text
            for block in response.content
            if block.type == "text"
        )