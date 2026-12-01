from functools import lru_cache

from openai import OpenAI

from app.core.config import settings


@lru_cache(maxsize=1)
def get_qwen_client() -> OpenAI:
    if not settings.QWEN_API_KEY:
        raise ValueError("QWEN_API_KEY is not configured.")

    if not settings.QWEN_BASE_URL:
        raise ValueError("QWEN_BASE_URL is not configured.")

    return OpenAI(
        api_key=settings.QWEN_API_KEY,
        base_url=settings.QWEN_BASE_URL,
        timeout=60.0,
        max_retries=2,
    )
