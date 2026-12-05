"""Application configuration loaded from environment variables and defaults."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "data" / "db" / "support_tickets.db"


class Settings(BaseSettings):
    """Centralized configuration for API, database, ML models, and LLM provider."""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Application ---
    app_name: str = "AI-Powered Customer Support Automation & Ticket Intelligence System"
    app_env: str = "development"
    debug: bool = True
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_base_url: str = "http://localhost:8000"

    # --- Paths ---
    base_dir: Path = BASE_DIR
    data_dir: Path = BASE_DIR / "data"
    raw_data_dir: Path = BASE_DIR / "data" / "raw"
    kb_dir: Path = BASE_DIR / "data" / "knowledge_base"
    vector_store_dir: Path = BASE_DIR / "data" / "vector_store"
    db_dir: Path = BASE_DIR / "data" / "db"
    models_dir: Path = BASE_DIR / "models"

    # --- Database ---
    database_url: str = Field(default=f"sqlite:///{DEFAULT_DB_PATH.as_posix()}")

    # --- ML / NLP Models ---
    classifier_backend: Literal["sklearn", "distilbert"] = "sklearn"
    sentiment_model_name: str = "distilbert-base-uncased-finetuned-sst-2-english"
    embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    duplicate_similarity_threshold: float = 0.85
    rag_top_k: int = 3

    # --- Configurable LLM Provider for RAG Auto-Reply ---
    llm_provider: Literal["template", "openai", "gemini", "ollama", "huggingface"] = "template"
    llm_model: str = "gpt-4o-mini"
    llm_api_key: str = ""
    llm_base_url: str = ""
    llm_temperature: float = 0.2
    llm_max_tokens: int = 512

    def ensure_directories(self) -> None:
        """Create required local storage directories if they do not exist."""
        for directory in (
            self.data_dir,
            self.raw_data_dir,
            self.kb_dir,
            self.vector_store_dir,
            self.db_dir,
            self.models_dir,
        ):
            directory.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings and ensure required folders exist."""
    loaded = Settings()
    loaded.ensure_directories()
    return loaded


settings = get_settings()
