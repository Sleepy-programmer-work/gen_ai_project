import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    GEMINI_API_KEY: str
    MODEL_NAME: str = "gemini-2.5-flash"
    TEMPERATURE: float = 0.2
    MAX_TOKENS: int = 4000
    DATABASE_URL: str = "sqlite:///./papers.db"
    UPLOAD_DIR: str = "uploads"

    # Search for .env first at backend/app, backend, and project root
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env", "../../.env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings(_env_file=os.getenv("ENV_FILE_PATH", ".env"))
