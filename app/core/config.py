from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    ENV: str = "dev"
    LLM_PROVIDER: str = "ollama"
    LLM_MODEL: str = "llama3.1"
    OPENAI_API_KEY: Optional[str] = None
    LLM_BASE_URL: str = "http://localhost:11434"
    DB_URL: str = "sqlite:///./local.db"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    LOG_LEVEL: str = "INFO"
    VECTORSTORE_DIR: str = "data/chroma"
    RAG_API_KEY: str = "changeme"
    # add any other config here with sensible defaults

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
