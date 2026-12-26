from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import get_db
from app.models.entities import MonitoringZone, SpeedViolation
from app.schemas.schemas import SpeedViolationOut
from app.utils.file_utils import safe_resolve_child

router = APIRouter(prefix="/violations", tags=["Violations"])


def _serialize_violation(v: SpeedViolation, zone_name: str | None) -> SpeedViolationOut:
    return SpeedViolationOut(
        id=v.id,
        video_id=v.video_id,
        zone_id=v.zone_id,
        zone_name=zone_name or "General Rural Road",
        tracking_id=v.tracking_id,
        vehicle_class=v.vehicle_class,
        estimated_speed_kmh=v.estimated_speed_kmh,
        speed_limit_kmh=v.speed_limit_kmh,
        excess_speed_kmh=v.excess_speed_kmh,
        severity=v.severity,
        calibration_method=v.calibration_method,
        calibration=json.loads(v.calibration_json) if v.calibration_json else None,
        is_reliable=v.is_reliable,
        evidence_frame_filename=v.evidence_frame_filename,
        evidence_frame_url=(
            f"/api/violations/{v.id}/evidence" if v.evidence_frame_filename else None
        ),
        detection_timestamp=v.detection_timestamp,
        is_demo=v.is_demo,
        created_at=v.created_at,
    )


@router.get("", response_model=list[SpeedViolationOut])
def list_violations(
    zone_id: int | None = None,
    video_id: int | None = None,
    severity: str | None = Query(default=None, pattern="^(warning|critical)$"),
    vehicle_class: str | None = None,
    data_source: str = Query(default="all", pattern="^(all|real|demo)$"),
    limit: int = Query(default=150, ge=1, le=500),
    db: Session = Depends(get_db),
):
    query = db.query(SpeedViolation)
    if zone_id is not None:
        query = query.filter(SpeedViolation.zone_id == zone_id)
    if video_id is not None:
        query = query.filter(SpeedViolation.video_id == video_id)
    if severity:
        query = query.filter(SpeedViolation.severity == severity)
    if vehicle_class:
        query = query.filter(SpeedViolation.vehicle_class == vehicle_class.lower())
    if data_source == "real":
        query = query.filter(SpeedViolation.is_demo.is_(False))
    elif data_source == "demo":
        query = query.filter(SpeedViolation.is_demo.is_(True))

    rows = query.order_by(SpeedViolation.detection_timestamp.desc()).limit(limit).all()
    zone_map = {z.id: z.name for z in db.query(MonitoringZone).all()}
    return [_serialize_violation(v, zone_map.get(v.zone_id)) for v in rows]


@router.get("/{violation_id}", response_model=SpeedViolationOut)
def get_violation(violation_id: int, db: Session = Depends(get_db)):
    row = db.query(SpeedViolation).filter(SpeedViolation.id == violation_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Violation record not found.")
    zone_name = None
    if row.zone_id:
        zone = db.query(MonitoringZone).filter(MonitoringZone.id == row.zone_id).first()
        zone_name = zone.name if zone else None
    return _serialize_violation(row, zone_name)


@router.get("/{violation_id}/evidence")
def get_violation_evidence(violation_id: int, db: Session = Depends(get_db)):
    row = db.query(SpeedViolation).filter(SpeedViolation.id == violation_id).first()
    if not row or not row.evidence_frame_filename:
        raise HTTPException(status_code=404, detail="Evidence frame not available for this violation.")
    path = safe_resolve_child(settings.evidence_path, row.evidence_frame_filename)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Evidence frame file missing on disk.")
    return FileResponse(path, media_type="image/jpeg", filename=row.evidence_frame_filename)
