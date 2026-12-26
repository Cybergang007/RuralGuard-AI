from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.entities import SystemSetting

DEFAULT_SETTINGS_DEFINITIONS: list[dict[str, Any]] = [
    {
        "key": "default_speed_limit_kmh",
        "value": str(settings.default_speed_limit_kmh),
        "value_type": "float",
        "description": "Default speed limit (km/h) applied to new videos and unassigned zones.",
    },
    {
        "key": "warning_excess_kmh",
        "value": str(settings.warning_excess_kmh),
        "value_type": "float",
        "description": "Excess speed threshold (km/h) above limit classified as warning severity.",
    },
    {
        "key": "critical_excess_kmh",
        "value": str(settings.critical_excess_kmh),
        "value_type": "float",
        "description": "Excess speed threshold (km/h) above limit classified as critical severity.",
    },
    {
        "key": "detection_confidence",
        "value": str(settings.default_confidence),
        "value_type": "float",
        "description": "Minimum YOLO detection confidence score (0.10 to 0.95).",
    },
    {
        "key": "processing_fps",
        "value": str(settings.default_processing_fps),
        "value_type": "int",
        "description": "Target frame sampling rate (FPS) when processing uploaded videos.",
    },
    {
        "key": "default_pixels_per_meter",
        "value": str(settings.default_pixels_per_meter),
        "value_type": "float",
        "description": "Default fallback linear calibration (pixels per meter) when zone lacks calibration.",
    },
    {
        "key": "yolo_model_name",
        "value": settings.yolo_model_name,
        "value_type": "string",
        "description": "Ultralytics YOLO model filename located in backend/models or auto-downloaded.",
    },
    {
        "key": "demo_mode_enabled",
        "value": "true",
        "value_type": "bool",
        "description": "Display clearly labeled demonstration records alongside real processed videos.",
    },
]


def parse_typed_value(raw: str, value_type: str) -> Any:
    if value_type == "float":
        return float(raw)
    if value_type == "int":
        return int(float(raw))
    if value_type == "bool":
        return raw.strip().lower() in {"1", "true", "yes", "on"}
    return raw


def ensure_default_settings(db: Session) -> None:
    existing_keys = {row.key for row in db.query(SystemSetting.key).all()}
    for item in DEFAULT_SETTINGS_DEFINITIONS:
        if item["key"] not in existing_keys:
            db.add(
                SystemSetting(
                    key=item["key"],
                    value=item["value"],
                    value_type=item["value_type"],
                    description=item["description"],
                )
            )
    db.commit()


def get_setting_value(db: Session, key: str, default: Any = None) -> Any:
    row = db.query(SystemSetting).filter(SystemSetting.key == key).first()
    if row is None:
        return default
    try:
        return parse_typed_value(row.value, row.value_type)
    except (ValueError, TypeError):
        return default


def get_all_settings(db: Session) -> dict[str, Any]:
    ensure_default_settings(db)
    rows = db.query(SystemSetting).order_by(SystemSetting.key.asc()).all()
    return {row.key: parse_typed_value(row.value, row.value_type) for row in rows}
