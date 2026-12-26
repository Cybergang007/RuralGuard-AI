from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.entities import Alert, MonitoringZone
from app.schemas.schemas import AlertOut

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("", response_model=list[AlertOut])
def list_alerts(
    unread_only: bool = False,
    severity: str | None = Query(default=None, pattern="^(info|warning|critical)$"),
    limit: int = Query(default=100, ge=1, le=300),
    db: Session = Depends(get_db),
):
    query = db.query(Alert)
    if unread_only:
        query = query.filter(Alert.is_read.is_(False))
    if severity:
        query = query.filter(Alert.severity == severity)
    rows = query.order_by(Alert.created_at.desc()).limit(limit).all()
    zone_map = {z.id: z.name for z in db.query(MonitoringZone).all()}

    return [
        AlertOut(
            id=a.id,
            alert_type=a.alert_type,
            severity=a.severity,
            title=a.title,
            message=a.message,
            zone_id=a.zone_id,
            zone_name=zone_map.get(a.zone_id) if a.zone_id else None,
            video_id=a.video_id,
            tracking_id=a.tracking_id,
            is_read=a.is_read,
            is_acknowledged=a.is_acknowledged,
            acknowledged_at=a.acknowledged_at,
            is_demo=a.is_demo,
            created_at=a.created_at,
        )
        for a in rows
    ]


@router.put("/{alert_id}/acknowledge", response_model=AlertOut)
def acknowledge_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found.")
    alert.is_read = True
    alert.is_acknowledged = True
    alert.acknowledged_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(alert)

    zone_name = None
    if alert.zone_id:
        zone = db.query(MonitoringZone).filter(MonitoringZone.id == alert.zone_id).first()
        zone_name = zone.name if zone else None

    return AlertOut(
        id=alert.id,
        alert_type=alert.alert_type,
        severity=alert.severity,
        title=alert.title,
        message=alert.message,
        zone_id=alert.zone_id,
        zone_name=zone_name,
        video_id=alert.video_id,
        tracking_id=alert.tracking_id,
        is_read=alert.is_read,
        is_acknowledged=alert.is_acknowledged,
        acknowledged_at=alert.acknowledged_at,
        is_demo=alert.is_demo,
        created_at=alert.created_at,
    )


@router.put("/{alert_id}/read")
def mark_alert_read(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found.")
    alert.is_read = True
    db.commit()
    return {"id": alert_id, "is_read": True}
