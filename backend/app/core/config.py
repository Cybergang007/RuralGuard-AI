from __future__ import annotations

import logging
from pathlib import Path
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env."""

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "RuralGuard AI"
    app_version: str = "1.0.0"
    app_env: str = "development"
    api_prefix: str = "/api"

    database_url: str = f"sqlite:///{(BACKEND_ROOT / 'ruralguard.db').as_posix()}"

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"

    upload_dir: str = "uploads"
    processed_dir: str = "processed"
    evidence_dir: str = "evidence"
    models_dir: str = "models"
    max_upload_size_mb: int = 200
    allowed_video_extensions: str = ".mp4,.avi,.mov"

    yolo_model_name: str = "yolov8n.pt"
    yolo_tracker: str = "bytetrack.yaml"
    default_confidence: float = 0.35

    default_speed_limit_kmh: float = 50.0
    warning_excess_kmh: float = 10.0
    critical_excess_kmh: float = 25.0
    default_processing_fps: int = 15
    default_pixels_per_meter: float = 20.0

    seed_demo_data: bool = True

    @field_validator("max_upload_size_mb")
    @classmethod
    def validate_upload_size(cls, value: int) -> int:
        if value < 1 or value > 2048:
            raise ValueError("max_upload_size_mb must be between 1 and 2048")
        return value

    @property
    def cors_origin_list(self) -> List[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]

    @property
    def allowed_extensions_set(self) -> set[str]:
        return {
            ext.strip().lower() if ext.strip().startswith(".") else f".{ext.strip().lower()}"
            for ext in self.allowed_video_extensions.split(",")
            if ext.strip()
        }

    @property
    def upload_path(self) -> Path:
        path = Path(self.upload_dir)
        return path if path.is_absolute() else BACKEND_ROOT / path

    @property
    def processed_path(self) -> Path:
        path = Path(self.processed_dir)
        return path if path.is_absolute() else BACKEND_ROOT / path

    @property
    def evidence_path(self) -> Path:
        path = Path(self.evidence_dir)
        return path if path.is_absolute() else BACKEND_ROOT / path

    @property
    def models_path(self) -> Path:
        path = Path(self.models_dir)
        return path if path.is_absolute() else BACKEND_ROOT / path

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    def ensure_directories(self) -> None:
        for directory in (self.upload_path, self.processed_path, self.evidence_path, self.models_path):
            directory.mkdir(parents=True, exist_ok=True)


settings = Settings()


def configure_logging() -> None:
    level = logging.INFO if settings.app_env == "production" else logging.DEBUG
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("matplotlib").setLevel(logging.WARNING)
