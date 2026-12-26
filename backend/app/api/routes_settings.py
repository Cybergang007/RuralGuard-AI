from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.seed import seed_demo_database
from app.database.session import get_db
from app.models.entities import Alert, MonitoringZone, SpeedMeasurement, SpeedViolation, SystemSetting, UploadedVideo, VehicleDetection
from app.schemas.schemas import SettingItemOut, SettingsUpdateRequest
from app.services.settings_service import ensure_default_settings, parse_typed_value

router = APIRouter(prefix="/settings", tags=["Settings"])


@router.get("", response_model=list[SettingItemOut])
def get_settings(db: Session = Depends(get_db)):
    ensure_default_settings(db)
    rows = db.query(SystemSetting).order_by(SystemSetting.key.asc()).all()
    return [
        SettingItemOut(
            key=r.key,
            value=parse_typed_value(r.value, r.value_type),
            raw_value=r.value,
            value_type=r.value_type,
            description=r.description,
            updated_at=r.updated_at,
        )
        for r in rows
    ]


@router.put("", response_model=list[SettingItemOut])
def update_settings(payload: SettingsUpdateRequest, db: Session = Depends(get_db)):
    ensure_default_settings(db)
    existing = {r.key: r for r in db.query(SystemSetting).all()}

    for key, val in payload.settings.items():
        if key not in existing:
            raise HTTPException(status_code=400, detail=f"Unknown setting key: '{key}'.")
        row = existing[key]
        if row.value_type == "float":
            try:
                num = float(val)
            except (TypeError, ValueError):
                raise HTTPException(status_code=400, detail=f"Setting '{key}' must be a valid number.")
            if key == "detection_confidence" and not (0.1 <= num <= 0.95):
                raise HTTPException(status_code=400, detail="detection_confidence must be between 0.1 and 0.95.")
            if key in {"default_speed_limit_kmh", "default_pixels_per_meter"} and num <= 0:
                raise HTTPException(status_code=400, detail=f"'{key}' must be greater than 0.")
            if key in {"warning_excess_kmh", "critical_excess_kmh"} and num < 0:
                raise HTTPException(status_code=400, detail=f"'{key}' cannot be negative.")
            row.value = str(round(num, 4))
        elif row.value_type == "int":
            try:
                ival = int(val)
            except (TypeError, ValueError):
                raise HTTPException(status_code=400, detail=f"Setting '{key}' must be an integer.")
            if key == "processing_fps" and not (1 <= ival <= 60):
                raise HTTPException(status_code=400, detail="processing_fps must be between 1 and 60.")
            row.value = str(ival)
        elif row.value_type == "bool":
            row.value = "true" if str(val).lower() in {"1", "true", "yes", "on"} else "false"
        else:
            row.value = str(val).strip()

    db.commit()
    rows = db.query(SystemSetting).order_by(SystemSetting.key.asc()).all()
    return [
        SettingItemOut(
            key=r.key,
            value=parse_typed_value(r.value, r.value_type),
            raw_value=r.value,
            value_type=r.value_type,
            description=r.description,
            updated_at=r.updated_at,
        )
        for r in rows
    ]


@router.post("/demo-data/reseed")
def reseed_demo_data(db: Session = Depends(get_db)) -> dict[str, Any]:
    """Reset and regenerate clearly labeled DEMO DATA records."""
    seed_demo_database(db, force=True)
    return {"status": "ok", "message": "Demonstration dataset has been regenerated (labeled DEMO DATA)."}


@router.delete("/demo-data/clear")
def clear_demo_data(db: Session = Depends(get_db)) -> dict[str, Any]:
    """Remove all seeded DEMO DATA records while preserving real uploaded videos."""
    db.query(Alert).filter(Alert.is_demo.is_(True)).delete()
    db.query(SpeedViolation).filter(SpeedViolation.is_demo.is_(True)).delete()
    db.query(SpeedMeasurement).filter(SpeedMeasurement.is_demo.is_(True)).delete()
    db.query(VehicleDetection).filter(VehicleDetection.is_demo.is_(True)).delete()
    db.query(UploadedVideo).filter(UploadedVideo.is_demo.is_(True)).delete()
    db.query(MonitoringZone).filter(MonitoringZone.is_demo.is_(True)).delete()
    db.commit()
    return {"status": "ok", "message": "All demonstration records removed."}
