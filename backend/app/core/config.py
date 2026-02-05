"""
Application Configuration

Uses Pydantic Settings for environment-based configuration.
"""
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )
    
    # ===========================================
    # APPLICATION
    # ===========================================
    APP_NAME: str = "DocuFlow AI"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = "change-me-in-production"
    
    # ===========================================
    # API
    # ===========================================
    API_V1_PREFIX: str = "/api/v1"
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    RATE_LIMIT_PER_MINUTE: int = 100
    
    # ===========================================
    # DATABASE
    # ===========================================
    POSTGRES_USER: str = "docuflow"
    POSTGRES_PASSWORD: str = "docuflow_secret"
    POSTGRES_DB: str = "docuflow"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    USE_SQLITE: bool = True  # Set to False in production
    
    @property
    def DATABASE_URL(self) -> str:
        """Construct database URL from components."""
        if self.USE_SQLITE:
            return "sqlite+aiosqlite:///./docuflow.db"
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    @property
    def DATABASE_URL_SYNC(self) -> str:
        """Synchronous database URL for Alembic."""
        if self.USE_SQLITE:
            return "sqlite:///./docuflow.db"
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    # ===========================================
    # REDIS
    # ===========================================
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # ===========================================
    # OPENAI
    # ===========================================
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4-turbo-preview"
    OPENAI_MAX_TOKENS: int = 4096
    
    # ===========================================
    # FILE STORAGE
    # ===========================================
    STORAGE_TYPE: str = "local"  # "local" or "s3"
    UPLOAD_DIR: str = "./uploads"
    GENERATED_DIR: str = "./generated"
    TEMP_DIR: str = "./temp"
    MAX_UPLOAD_SIZE: int = 52428800  # 50MB
    ALLOWED_EXTENSIONS: List[str] = ["xlsx", "xls", "docx"]
    
    # S3 Configuration
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_REGION: str = "us-east-1"
    S3_BUCKET: str = ""
    
    # ===========================================
    # WORKER
    # ===========================================
    CELERY_WORKER_CONCURRENCY: int = 4
    CELERY_TASK_TIME_LIMIT: int = 300
    MAX_DOCUMENTS_PER_JOB: int = 1000
    MAX_ROWS_PER_EXCEL: int = 1000
    
    # ===========================================
    # LOGGING
    # ===========================================
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # "json" or "console"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Global settings instance
settings = get_settings()
