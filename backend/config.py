"""
Podsite configuration using pydantic-settings.
Loads all environment variables from .env file.
"""

import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Application
    app_env: str = "development"
    secret_key: str = "replace-with-random-32-char-string"
    allowed_origins: str = "http://localhost:3000"

    # Database
    database_url: str = "sqlite:///./podsite.db"

    # Redis / Celery
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"

    # LLM (Groq)
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"

    # Kokoro TTS
    kokoro_voice_speaker1: str = "af_heart"
    kokoro_voice_speaker2: str = "am_liam"
    kokoro_sample_rate: int = 24000

    # Audio settings
    audio_pause_between_segments_ms: int = 200
    artifacts_dir: str = "./artifacts"

    # Scraper (Firecrawl)
    firecrawl_api_key: str = ""
    scraper_timeout_seconds: int = 30
    scraper_max_content_words: int = 2500

    # Podcast generation limits
    max_duration_minutes: int = 20
    words_per_minute: int = 150

    model_config = {
        "env_file": Path(__file__).resolve().parent.parent / ".env",
        "case_sensitive": False,
        "extra": "ignore",
    }


settings = Settings()
