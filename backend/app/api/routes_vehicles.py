from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.entities import SpeedMeasurement, VehicleDetection

router = APIRouter(prefix="/vehicles", tags=["Vehicles"])


@router.get("")
def list_vehicles(
    video_id: int | None = None,
    zone_id: int | None = None,
    vehicle_class: str | None = None,
    data_source: str = Query(default="all", pattern="^(all|real|demo)$"),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """List tracked vehicles with their latest calibrated speed estimates."""
    query = db.query(SpeedMeasurement)
    if video_id is not None:
        query = query.filter(SpeedMeasurement.video_id == video_id)
    if zone_id is not None:
        query = query.filter(SpeedMeasurement.zone_id == zone_id)
    if vehicle_class:
        query = query.filter(SpeedMeasurement.vehicle_class == vehicle_class.lower())
    if data_source == "real":
        query = query.filter(SpeedMeasurement.is_demo.is_(False))
    elif data_source == "demo":
        query = query.filter(SpeedMeasurement.is_demo.is_(True))

    rows = query.order_by(SpeedMeasurement.created_at.desc()).limit(limit).all()
    total_raw_detections = db.query(VehicleDetection).count()

    return {
        "total_returned": len(rows),
        "total_frame_detections": total_raw_detections,
        "items": [
            {
                "id": r.id,
                "video_id": r.video_id,
                "zone_id": r.zone_id,
                "tracking_id": r.tracking_id,
                "vehicle_class": r.vehicle_class,
                "estimated_speed_kmh": r.estimated_speed_kmh,
                "distance_meters": r.distance_meters,
                "duration_seconds": r.duration_seconds,
                "sample_count": r.sample_count,
                "calibration_method": r.calibration_method,
                "confidence_score": r.confidence_score,
                "is_reliable": r.is_reliable,
                "reliability_note": r.reliability_note,
                "timestamp_sec": r.timestamp_sec,
                "is_demo": r.is_demo,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ],
    }
