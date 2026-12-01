from functools import lru_cache

from anthropic import Anthropic

from app.core.config import settings


@lru_cache(maxsize=1)
def get_claude_client() -> Anthropic:
    if not settings.ANTHROPIC_API_KEY:
        raise ValueError("ANTHROPIC_API_KEY is not configured.")

    return Anthropic(
        api_key=settings.ANTHROPIC_API_KEY,
        timeout=120.0,
        max_retries=2,
    )