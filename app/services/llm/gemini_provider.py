import time

from google.genai import types
from google.genai.errors import ServerError

from app.clients.gemini_client import get_gemini_client
from app.core.config import settings


class GeminiProvider:

    def __init__(self):
        self.client = get_gemini_client()
        self.model = settings.GEMINI_MODEL
        self.provider = "gemini"

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> str:

        # max_retries = 3
        #
        # for attempt in range(max_retries):
        #
        #     try:
        response = self.client.models.generate_content(
            model=self.model,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.2,
                max_output_tokens=2048,
            ),
        )

        answer = response.text

        if not answer:
            raise RuntimeError(
                "Gemini returned an empty response"
            )

        return answer

            # except ServerError as exc:
            #
            #     if exc.code != 503 or attempt == max_retries - 1:
            #         raise
            #
            #     wait_time = 2 ** (attempt + 1)
            #
            #     print(
            #         f"Gemini unavailable. Retrying in {wait_time}s..."
            #     )
            #
            #     time.sleep(wait_time)

        raise RuntimeError("Gemini request failed after retries")