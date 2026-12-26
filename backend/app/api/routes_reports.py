from __future__ import annotations

import csv
import io
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.entities import MonitoringZone, SpeedViolation

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/export")
def export_violations_report(
    format: str = Query(default="csv", pattern="^(csv|json)$"),
    data_source: str = Query(default="all", pattern="^(all|real|demo)$"),
    db: Session = Depends(get_db),
):
    query = db.query(SpeedViolation)
    if data_source == "real":
        query = query.filter(SpeedViolation.is_demo.is_(False))
    elif data_source == "demo":
        query = query.filter(SpeedViolation.is_demo.is_(True))

    rows = query.order_by(SpeedViolation.detection_timestamp.desc()).all()
    zone_map = {z.id: z.name for z in db.query(MonitoringZone).all()}

    if format == "json":
        payload = [
            {
                "id": r.id,
                "video_id": r.video_id,
                "zone_name": zone_map.get(r.zone_id, "General Rural Road"),
                "tracking_id": r.tracking_id,
                "vehicle_class": r.vehicle_class,
                "estimated_speed_kmh": r.estimated_speed_kmh,
                "speed_limit_kmh": r.speed_limit_kmh,
                "excess_speed_kmh": r.excess_speed_kmh,
                "severity": r.severity,
                "calibration_method": r.calibration_method,
                "is_reliable": r.is_reliable,
                "detection_timestamp": r.detection_timestamp.isoformat(),
                "data_origin": "DEMO DATA" if r.is_demo else "REAL VIDEO PROCESSING",
            }
            for r in rows
        ]
        return {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "disclaimer": "RuralGuard AI prototype report — speed values are calibrated estimates, not certified enforcement measurements.",
            "record_count": len(payload),
            "records": payload,
        }

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(
        [
            "ID",
            "Video ID",
            "Zone Name",
            "Tracking ID",
            "Vehicle Class",
            "Estimated Speed (km/h)",
            "Speed Limit (km/h)",
            "Excess Speed (km/h)",
            "Severity",
            "Calibration Method",
            "Reliable Estimate",
            "Timestamp (UTC)",
            "Data Origin",
        ]
    )
    for r in rows:
        writer.writerow(
            [
                r.id,
                r.video_id,
                zone_map.get(r.zone_id, "General Rural Road"),
                r.tracking_id,
                r.vehicle_class,
                r.estimated_speed_kmh,
                r.speed_limit_kmh,
                r.excess_speed_kmh,
                r.severity,
                r.calibration_method,
                "Yes" if r.is_reliable else "No",
                r.detection_timestamp.isoformat(),
                "DEMO DATA" if r.is_demo else "REAL VIDEO PROCESSING",
            ]
        )
    buffer.seek(0)
    filename = f"ruralguard_violations_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M')}.csv"
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
