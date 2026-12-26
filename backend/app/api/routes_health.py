from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.ai.detector import check_model_availability
from app.core.config import settings
from app.database.session import get_db
from app.models.entities import Alert, MonitoringZone, UploadedVideo
from app.services.settings_service import get_setting_value

router = APIRouter(tags=["Health"])


@router.get("/health")
def get_health(db: Session = Depends(get_db)) -> dict[str, Any]:
    """System health check including database connectivity and YOLO model readiness."""
    db_ok = True
    try:
        db.execute(func.count(MonitoringZone.id)).scalar()
    except Exception:
        db_ok = False

    model_name = str(get_setting_value(db, "yolo_model_name", settings.yolo_model_name))
    availability = check_model_availability(model_name)

    real_videos = db.query(func.count(UploadedVideo.id)).filter(UploadedVideo.is_demo.is_(False)).scalar() or 0
    demo_videos = db.query(func.count(UploadedVideo.id)).filter(UploadedVideo.is_demo.is_(True)).scalar() or 0
    unread_alerts = db.query(func.count(Alert.id)).filter(Alert.is_read.is_(False)).scalar() or 0

    return {
        "status": "ok" if db_ok else "degraded",
        "app_name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env,
        "database_connected": db_ok,
        "ai_model": {
            "available": availability.available,
            "model_name": availability.model_name,
            "model_path": availability.model_path,
            "weights_present": availability.weights_present,
            "ultralytics_installed": availability.ultralytics_installed,
            "device": availability.device,
            "tracker": availability.tracker,
            "message": availability.message,
        },
        "data_summary": {
            "real_videos_count": int(real_videos),
            "demo_videos_count": int(demo_videos),
            "unread_alerts_count": int(unread_alerts),
        },
        "prototype_notice": (
            "RuralGuard AI is a road safety decision-support prototype. Speed values are "
            "calibrated video estimates and do not constitute certified enforcement measurements."
        ),
    }
