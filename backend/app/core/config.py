"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    secret_key: str = "dev-secret-change-in-production"
    access_token_expire_minutes: int = 10080

    database_url: str = "sqlite:///./playextempore.db"

    stt_provider: str = "faster_whisper"
    whisper_model_size: str = "base.en"
    whisper_compute_type: str = "int8"

    grammar_provider: str = "gector"
    llm_provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b"

    groq_api_key: str = ""
    gemini_api_key: str = ""


settings = Settings()
