from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # API Keys
    openai_api_key: Optional[str] = "test-key"  # Default for testing
    cohere_api_key: Optional[str] = "test-key"  # Default for testing
    qdrant_api_key: Optional[str] = None

    # Service Configuration
    qdrant_url: Optional[str] = "http://localhost:6333"
    qdrant_host: Optional[str] = "localhost"
    qdrant_port: Optional[int] = 6333

    # Application Settings
    log_level: str = "INFO"
    debug: bool = False
    max_concurrent_queries: int = 100
    query_timeout_seconds: int = 30
    collection_name: str = "rag-chatbot"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Create a single instance of settings
settings = Settings()