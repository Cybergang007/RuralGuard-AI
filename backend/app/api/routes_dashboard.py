from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.entities import (
    Alert,
    MonitoringZone,
    SpeedMeasurement,
    SpeedViolation,
    UploadedVideo,
)
from app.services.settings_service import get_setting_value

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def _apply_source_filter(query, model, data_source: str):
    if data_source == "real":
        return query.filter(model.is_demo.is_(False))
    if data_source == "demo":
        return query.filter(model.is_demo.is_(True))
    return query


@router.get("/summary")
def get_dashboard_summary(
    data_source: str = Query(default="all", pattern="^(all|real|demo)$"),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return KPIs and recent violations for the RuralGuard AI overview dashboard."""
    effective_source = data_source
    if data_source == "all" and not bool(get_setting_value(db, "demo_mode_enabled", True)):
        effective_source = "real"

    m_q = _apply_source_filter(db.query(SpeedMeasurement), SpeedMeasurement, effective_source)
    v_q = _apply_source_filter(db.query(SpeedViolation), SpeedViolation, effective_source)
    vid_q = _apply_source_filter(db.query(UploadedVideo), UploadedVideo, effective_source)

    vehicles_detected = m_q.count()
    speed_violations = v_q.count()
    avg_speed = (
        _apply_source_filter(
            db.query(func.avg(SpeedMeasurement.estimated_speed_kmh)).filter(SpeedMeasurement.is_reliable.is_(True)),
            SpeedMeasurement,
            effective_source,
        ).scalar()
    )
    high_risk_locations = (
        db.query(func.count(MonitoringZone.id))
        .filter(MonitoringZone.risk_level.in_(["high", "critical"]))
        .scalar()
        or 0
    )
    videos_processed = vid_q.filter(UploadedVideo.status.in_(["completed", "demo_seeded"])).count()
    real_videos_processed = (
        db.query(func.count(UploadedVideo.id))
        .filter(UploadedVideo.is_demo.is_(False), UploadedVideo.status == "completed")
        .scalar()
        or 0
    )
    demo_records_present = (
        db.query(func.count(SpeedMeasurement.id)).filter(SpeedMeasurement.is_demo.is_(True)).scalar() or 0
    ) > 0
    unread_alerts = db.query(func.count(Alert.id)).filter(Alert.is_read.is_(False)).scalar() or 0

    recent_violations_rows = (
        v_q.order_by(SpeedViolation.detection_timestamp.desc()).limit(10).all()
    )
    zone_map = {z.id: z.name for z in db.query(MonitoringZone).all()}

    recent_violations = [
        {
            "id": row.id,
            "video_id": row.video_id,
            "tracking_id": row.tracking_id,
            "vehicle_class": row.vehicle_class,
            "estimated_speed_kmh": row.estimated_speed_kmh,
            "speed_limit_kmh": row.speed_limit_kmh,
            "excess_speed_kmh": row.excess_speed_kmh,
            "severity": row.severity,
            "detection_timestamp": row.detection_timestamp.isoformat(),
            "zone_id": row.zone_id,
            "zone_name": zone_map.get(row.zone_id, "General Rural Road"),
            "is_reliable": row.is_reliable,
            "is_demo": row.is_demo,
            "evidence_frame_url": (
                f"/api/violations/{row.id}/evidence" if row.evidence_frame_filename else None
            ),
        }
        for row in recent_violations_rows
    ]

    violation_rate_pct = (
        round((speed_violations / vehicles_detected) * 100.0, 1) if vehicles_detected > 0 else 0.0
    )

    return {
        "data_source": effective_source,
        "contains_demo_data": effective_source in {"all", "demo"} and demo_records_present,
        "kpis": {
            "vehicles_detected": int(vehicles_detected),
            "speed_violations": int(speed_violations),
            "average_estimated_speed_kmh": round(float(avg_speed), 1) if avg_speed is not None else 0.0,
            "high_risk_locations": int(high_risk_locations),
            "videos_processed": int(videos_processed),
            "real_videos_processed": int(real_videos_processed),
            "violation_rate_pct": violation_rate_pct,
            "unread_alerts": int(unread_alerts),
        },
        "recent_violations": recent_violations,
    }


@router.get("/trends")
def get_dashboard_trends(
    data_source: str = Query(default="all", pattern="^(all|real|demo)$"),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return time-series detections, violation trends, speed bins, classes, and zone risk."""
    effective_source = data_source
    if data_source == "all" and not bool(get_setting_value(db, "demo_mode_enabled", True)):
        effective_source = "real"

    measurements = _apply_source_filter(db.query(SpeedMeasurement), SpeedMeasurement, effective_source).all()
    violations = _apply_source_filter(db.query(SpeedViolation), SpeedViolation, effective_source).all()
    zones = db.query(MonitoringZone).order_by(MonitoringZone.risk_score.desc()).all()

    daily_detections: dict[str, int] = defaultdict(int)
    daily_violations: dict[str, int] = defaultdict(int)
    class_counter: Counter[str] = Counter()
    speed_bins = {
        "0-30": 0,
        "31-45": 0,
        "46-60": 0,
        "61-75": 0,
        "76-90": 0,
        "90+": 0,
    }

    for m in measurements:
        day_key = m.created_at.strftime("%b %d")
        daily_detections[day_key] += 1
        class_counter[m.vehicle_class] += 1
        spd = m.estimated_speed_kmh
        if spd <= 30:
            speed_bins["0-30"] += 1
        elif spd <= 45:
            speed_bins["31-45"] += 1
        elif spd <= 60:
            speed_bins["46-60"] += 1
        elif spd <= 75:
            speed_bins["61-75"] += 1
        elif spd <= 90:
            speed_bins["76-90"] += 1
        else:
            speed_bins["90+"] += 1

    for v in violations:
        day_key = v.detection_timestamp.strftime("%b %d")
        daily_violations[day_key] += 1

    all_days = sorted(
        set(daily_detections.keys()) | set(daily_violations.keys()),
        key=lambda d: d,
    )
    over_time = [
        {
            "date": day,
            "detections": daily_detections[day],
            "violations": daily_violations[day],
        }
        for day in all_days
    ]

    speed_distribution = [{"range": k, "count": v} for k, v in speed_bins.items()]
    vehicle_breakdown = [
        {"vehicle_class": cls.title(), "count": count}
        for cls, count in class_counter.most_common()
    ]
    high_risk_zones = [
        {
            "id": z.id,
            "name": z.name,
            "risk_score": z.risk_score,
            "risk_level": z.risk_level,
            "speed_limit_kmh": z.speed_limit_kmh,
            "is_demo": z.is_demo,
        }
        for z in zones[:6]
    ]

    return {
        "data_source": effective_source,
        "over_time": over_time,
        "speed_distribution": speed_distribution,
        "vehicle_breakdown": vehicle_breakdown,
        "high_risk_zones": high_risk_zones,
    }
