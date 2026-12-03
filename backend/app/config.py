"""Configuration de l'application, lue depuis le fichier .env."""

from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Classe qui décrit TOUS les réglages de l'application."""

    DATABASE_URL: str
    REDIS_URL: str

    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    FREE_DAILY_LIMIT: int = 1000
    PRO_DAILY_LIMIT: int = 100000

    FREE_REVIEW_THRESHOLD: float = 0.30
    FREE_REJECT_THRESHOLD: float = 0.80

    AI_MODE: Literal["model", "mock"] = "model"
    AI_MODEL_PATH: str = str(
        PROJECT_ROOT / "ai" / "saved_models" / "random_forest_final.joblib"
    )
    AI_SCALER_PATH: str = str(
        PROJECT_ROOT / "ai" / "saved_models" / "standard_scaler.joblib"
    )

    WEBHOOK_TIMEOUT_SECONDS: int = 5
    WEBHOOK_MAX_ATTEMPTS: int = 3

    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "no-reply@fraudguard.local"
    FRONTEND_URL: str = "http://localhost:3000"
    INVITATION_EXPIRE_HOURS: int = 48
    PASSWORD_RESET_EXPIRE_MINUTES: int = 30
    PASSWORD_RESET_RATE_LIMIT_COUNT: int = 5
    PASSWORD_RESET_RATE_LIMIT_WINDOW_SECONDS: int = 900

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=True,
    )


settings = Settings()
