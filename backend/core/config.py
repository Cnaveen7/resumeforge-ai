import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/resumeforge"
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    GEMINI_API_KEY: str = ""
    PRIMARY_MODEL: str = "gemini-2.5-flash"
    SECONDARY_MODEL: str = "gemini-2.5-flash-lite"
    FALLBACK_MODEL: str = "gemini-2.5-flash-lite"
    EMBEDDING_MODEL: str = "text-embedding-004"
    
    # Storage settings
    UPLOAD_DIR: str = "uploads"

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()

# Ensure directories exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
