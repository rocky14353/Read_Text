"""
app/config.py — Application settings using pydantic-settings.
Reads from environment variables / .env file.
"""
from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central settings object. All values can be overridden via env vars."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── App ────────────────────────────────────────────────────
    app_name: str = "AI Reading Tutor"
    app_env: str = "development"
    debug: bool = False

    # ── Security ───────────────────────────────────────────────
    secret_key: str = "CHANGE_ME_IN_PRODUCTION_USE_SECRETS_TOKEN_HEX_32"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # ── Database ───────────────────────────────────────────────
    database_url: str = "sqlite+aiosqlite:///./data/db/reading_tutor.db"

    # ── CORS ───────────────────────────────────────────────────
    allowed_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.allowed_origins.split(",")]

    # ── File Upload ────────────────────────────────────────────
    max_file_size_mb: int = 10
    upload_dir: str = "./uploads"

    # ── Model Cache ────────────────────────────────────────────
    model_cache_dir: str = "./model_cache"

    # ── Whisper ────────────────────────────────────────────────
    whisper_model_size: str = "base"  # "base" fits 8GB RAM; use "small" with 16GB+
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"

    # ── OCR ────────────────────────────────────────────────────
    tesseract_cmd: str = "/usr/bin/tesseract"
    easyocr_languages: str = "en,hi"

    # ── TTS ────────────────────────────────────────────────────
    piper_models_dir: str = "./model_cache/piper"
    piper_default_voice: str = "en_US-lessac-medium"

    # ── Rate Limiting ──────────────────────────────────────────
    rate_limit_general: str = "60/minute"
    rate_limit_ocr: str = "10/minute"
    rate_limit_tts: str = "20/minute"
    rate_limit_auth: str = "5/minute"

    # ── Logging ────────────────────────────────────────────────
    log_level: str = "INFO"
    log_file: str = "./logs/app.log"

    @property
    def max_file_size_bytes(self) -> int:
        return self.max_file_size_mb * 1024 * 1024

    @property
    def upload_path(self) -> Path:
        p = Path(self.upload_dir)
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def model_cache_path(self) -> Path:
        p = Path(self.model_cache_dir)
        p.mkdir(parents=True, exist_ok=True)
        return p


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings singleton."""
    return Settings()
