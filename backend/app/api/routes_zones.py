from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.entities import MonitoringZone, SpeedMeasurement, SpeedViolation
from app.schemas.schemas import MonitoringZoneCreate, MonitoringZoneOut, MonitoringZoneUpdate
from app.services.risk_engine import recalculate_zone_risk

router = APIRouter(prefix="/risk-zones", tags=["Risk Zones"])


def _serialize_zone(db: Session, zone: MonitoringZone) -> MonitoringZoneOut:
    total_vehicles = (
        db.query(func.count(SpeedMeasurement.id))
        .filter(SpeedMeasurement.zone_id == zone.id)
        .scalar()
        or 0
    )
    total_violations = (
        db.query(func.count(SpeedViolation.id))
        .filter(SpeedViolation.zone_id == zone.id)
        .scalar()
        or 0
    )
    avg_speed = (
        db.query(func.avg(SpeedMeasurement.estimated_speed_kmh))
        .filter(SpeedMeasurement.zone_id == zone.id)
        .scalar()
    )
    return MonitoringZoneOut(
        id=zone.id,
        name=zone.name,
        description=zone.description,
        road_category=zone.road_category,
        speed_limit_kmh=zone.speed_limit_kmh,
        status=zone.status,
        pedestrian_activity=zone.pedestrian_activity,
        historical_incidents=zone.historical_incidents,
        calibration=json.loads(zone.calibration_json) if zone.calibration_json else None,
        risk_score=zone.risk_score,
        risk_level=zone.risk_level,
        risk_factors=json.loads(zone.risk_factors_json) if zone.risk_factors_json else None,
        total_vehicles=int(total_vehicles),
        total_violations=int(total_violations),
        avg_speed_kmh=round(float(avg_speed), 1) if avg_speed is not None else None,
        is_demo=zone.is_demo,
        created_at=zone.created_at,
        updated_at=zone.updated_at,
    )


@router.get("", response_model=list[MonitoringZoneOut])
def list_risk_zones(db: Session = Depends(get_db)):
    zones = db.query(MonitoringZone).order_by(MonitoringZone.risk_score.desc()).all()
    return [_serialize_zone(db, z) for z in zones]


@router.post("", response_model=MonitoringZoneOut, status_code=status.HTTP_201_CREATED)
def create_risk_zone(payload: MonitoringZoneCreate, db: Session = Depends(get_db)):
    exists = db.query(MonitoringZone).filter(MonitoringZone.name == payload.name).first()
    if exists:
        raise HTTPException(status_code=409, detail=f"Monitoring zone '{payload.name}' already exists.")

    zone = MonitoringZone(
        name=payload.name.strip(),
        description=payload.description.strip(),
        road_category=payload.road_category.strip(),
        speed_limit_kmh=payload.speed_limit_kmh,
        status=payload.status,
        pedestrian_activity=payload.pedestrian_activity,
        historical_incidents=payload.historical_incidents,
        calibration_json=json.dumps(payload.calibration.model_dump(mode="json"))
        if payload.calibration
        else None,
        is_demo=False,
    )
    db.add(zone)
    db.flush()
    recalculate_zone_risk(db, zone)
    db.commit()
    db.refresh(zone)
    return _serialize_zone(db, zone)


@router.put("/{zone_id}", response_model=MonitoringZoneOut)
def update_risk_zone(zone_id: int, payload: MonitoringZoneUpdate, db: Session = Depends(get_db)):
    zone = db.query(MonitoringZone).filter(MonitoringZone.id == zone_id).first()
    if not zone:
        raise HTTPException(status_code=404, detail="Monitoring zone not found.")

    update_data = payload.model_dump(exclude_unset=True)
    if "name" in update_data and update_data["name"] != zone.name:
        dup = db.query(MonitoringZone).filter(MonitoringZone.name == update_data["name"]).first()
        if dup:
            raise HTTPException(status_code=409, detail="Another zone with that name already exists.")
        zone.name = update_data["name"]
    if "description" in update_data:
        zone.description = update_data["description"]
    if "road_category" in update_data:
        zone.road_category = update_data["road_category"]
    if "speed_limit_kmh" in update_data:
        zone.speed_limit_kmh = update_data["speed_limit_kmh"]
    if "status" in update_data:
        zone.status = update_data["status"]
    if "pedestrian_activity" in update_data:
        zone.pedestrian_activity = update_data["pedestrian_activity"]
    if "historical_incidents" in update_data:
        zone.historical_incidents = update_data["historical_incidents"]
    if "calibration" in update_data:
        zone.calibration_json = (
            json.dumps(update_data["calibration"]) if update_data["calibration"] is not None else None
        )

    recalculate_zone_risk(db, zone)
    db.commit()
    db.refresh(zone)
    return _serialize_zone(db, zone)


@router.delete("/{zone_id}")
def delete_risk_zone(zone_id: int, db: Session = Depends(get_db)):
    zone = db.query(MonitoringZone).filter(MonitoringZone.id == zone_id).first()
    if not zone:
        raise HTTPException(status_code=404, detail="Monitoring zone not found.")
    db.delete(zone)
    db.commit()
    return {"deleted": True, "id": zone_id}
