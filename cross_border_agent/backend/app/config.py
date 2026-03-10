# app/config.py
import os
from typing import List, Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ─── App ────────────────────────────────────────────────
    APP_NAME: str = "Cross-Border E-Commerce Agent"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")

    # ─── Database ───────────────────────────────────────────
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://postgres:postgres@localhost:5432/cross_border_db"
    )
    DATABASE_ECHO: bool = False

    # ─── Redis ──────────────────────────────────────────────
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CACHE_TTL: int = 3600  # 1 hour

    # ─── OpenAI ─────────────────────────────────────────────
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = "gpt-4o"
    OPENAI_MAX_TOKENS: int = 4096

    # ─── Amazon API ─────────────────────────────────────────
    AMAZON_ACCESS_KEY: str = os.getenv("AMAZON_ACCESS_KEY", "")
    AMAZON_SECRET_KEY: str = os.getenv("AMAZON_SECRET_KEY", "")
    AMAZON_PARTNER_TAG: str = os.getenv("AMAZON_PARTNER_TAG", "")
    AMAZON_REGION: str = "us-east-1"

    # Amazon Advertising
    AMAZON_ADS_CLIENT_ID: str = os.getenv("AMAZON_ADS_CLIENT_ID", "")
    AMAZON_ADS_CLIENT_SECRET: str = os.getenv("AMAZON_ADS_CLIENT_SECRET", "")
    AMAZON_ADS_REFRESH_TOKEN: str = os.getenv("AMAZON_ADS_REFRESH_TOKEN", "")

    # ─── eBay API ───────────────────────────────────────────
    EBAY_APP_ID: str = os.getenv("EBAY_APP_ID", "")
    EBAY_CERT_ID: str = os.getenv("EBAY_CERT_ID", "")
    EBAY_DEV_ID: str = os.getenv("EBAY_DEV_ID", "")

    # ─── Google ─────────────────────────────────────────────
    GOOGLE_TRENDS_KEY: str = os.getenv("GOOGLE_TRENDS_KEY", "")
    GOOGLE_ADS_KEY: str = os.getenv("GOOGLE_ADS_KEY", "")

    # ─── Celery ─────────────────────────────────────────────
    CELERY_BROKER_URL: str = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/1")
    CELERY_RESULT_BACKEND: str = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/2")

    # ─── CORS ───────────────────────────────────────────────
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080", "*"]

    # ─── Email ──────────────────────────────────────────────
    SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT: int = 587
    SMTP_USER: str = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    EMAIL_FROM: str = os.getenv("EMAIL_FROM", "noreply@crossborder.ai")

    # ─── Rate Limiting ──────────────────────────────────────
    RATE_LIMIT_PER_MINUTE: int = 60

    # ─── File Storage ───────────────────────────────────────
    UPLOAD_DIR: str = "./uploads"
    REPORT_DIR: str = "./reports"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB

    # ─── Feature Weights for Product Scoring ────────────────
    SCORE_WEIGHT_DEMAND: float = 0.30
    SCORE_WEIGHT_COMPETITION: float = 0.25
    SCORE_WEIGHT_PROFIT: float = 0.25
    SCORE_WEIGHT_TREND: float = 0.10
    SCORE_WEIGHT_SUPPLY: float = 0.10

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
