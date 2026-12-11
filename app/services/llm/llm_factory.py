from fastapi import HTTPException

from app.services.llm.gemini_provider import GeminiProvider
from app.services.llm.groq_provider import GroqProvider
from app.services.llm.openai_provider import OpenAIProvider
from app.services.llm.qwen_provider import QwenProvider
from app.services.llm.claude_provider import ClaudeProvider


def get_llm_provider(provider: str):

    providers = {
        "openai": OpenAIProvider,
        "qwen": QwenProvider,
        "claude": ClaudeProvider,
        "gemini": GeminiProvider,
        "groq": GroqProvider,
    }

    provider_class = providers.get(provider.lower())

    if not provider_class:
        raise HTTPException(
            status_code=422,
            detail="Unsupported LLM provider.",
        )

    return provider_class()