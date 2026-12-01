import os

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()

class Settings(BaseSettings):
    APP_NAME: str = os.getenv("APP_NAME") or "Equipment Intelligence AI"
    APP_ENV: str = os.getenv("APP_ENV") or "production"
    DEBUG: bool = os.getenv("DEBUG")

    DATABASE_URL: str = os.getenv("DATABASE_URL") or ""

    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY") or ""
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL") or "gpt-4o-mini"

    QWEN_API_KEY: str = os.getenv("QWEN_API_KEY") or ""
    QWEN_BASE_URL: str = os.getenv("QWEN_BASE_URL") or ""

    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY") or ""
    CLAUDE_MODEL: str = os.getenv("CLAUDE_MODEL") or ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
