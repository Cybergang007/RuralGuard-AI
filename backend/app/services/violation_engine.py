from __future__ import annotations

from datetime import datetime, timezone
import json
from typing import Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.entities import Alert, MonitoringZone, SpeedViolation


def classify_severity(
    estimated_speed_kmh: float,
    speed_limit_kmh: float,
    warning_excess_kmh: float = 10.0,
    critical_excess_kmh: float = 25.0,
) -> tuple[str, float]:
    """
    Compare estimated speed against configured limit and return (severity, excess_speed_kmh).

    - normal: excess <= 0
    - warning: 0 < excess < critical_excess_kmh (note: any measurable exceedance flags at least warning)
    - critical: excess >= critical_excess_kmh
    """
    excess = round(estimated_speed_kmh - speed_limit_kmh, 2)
    if excess <= 0:
        return "normal", 0.0
    if excess >= critical_excess_kmh:
        return "critical", excess
    if excess >= warning_excess_kmh:
        return "warning", excess
    return "warning", excess


def is_speed_violation(
    estimated_speed_kmh: float,
    speed_limit_kmh: float,
    tolerance_kmh: float = 0.0,
) -> bool:
    """Return True if estimated speed exceeds configured limit plus optional tolerance."""
    return (estimated_speed_kmh - speed_limit_kmh) > tolerance_kmh


def record_violation_if_needed(
    db: Session,
    *,
    video_id: int,
    zone_id: int | None,
    tracking_id: int,
    vehicle_class: str,
    estimated_speed_kmh: float,
    speed_limit_kmh: float,
    warning_excess_kmh: float = 10.0,
    critical_excess_kmh: float = 25.0,
    calibration_method: str = "linear_ppm",
    calibration_dict: dict[str, Any] | None = None,
    is_reliable: bool = True,
    evidence_frame_filename: str | None = None,
    detection_timestamp: datetime | None = None,
    is_demo: bool = False,
) -> SpeedViolation | None:
    """
    Create a SpeedViolation (and corresponding dashboard Alert) if the vehicle
    exceeds the configured speed limit AND no violation already exists for
    (video_id, tracking_id).
    """
    if not is_speed_violation(estimated_speed_kmh, speed_limit_kmh):
        return None

    existing = (
        db.query(SpeedViolation)
        .filter(
            SpeedViolation.video_id == video_id,
            SpeedViolation.tracking_id == tracking_id,
        )
        .first()
    )
    if existing is not None:
        return None

    severity, excess = classify_severity(
        estimated_speed_kmh,
        speed_limit_kmh,
        warning_excess_kmh=warning_excess_kmh,
        critical_excess_kmh=critical_excess_kmh,
    )
    ts = detection_timestamp or datetime.now(timezone.utc)

    violation = SpeedViolation(
        video_id=video_id,
        zone_id=zone_id,
        tracking_id=tracking_id,
        vehicle_class=vehicle_class,
        estimated_speed_kmh=round(estimated_speed_kmh, 2),
        speed_limit_kmh=round(speed_limit_kmh, 2),
        excess_speed_kmh=excess,
        severity=severity,
        calibration_method=calibration_method,
        calibration_json=json.dumps(calibration_dict) if calibration_dict else None,
        is_reliable=is_reliable,
        evidence_frame_filename=evidence_frame_filename,
        detection_timestamp=ts,
        is_demo=is_demo,
    )
    db.add(violation)

    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        return None

    zone_name = "Unassigned Zone"
    if zone_id is not None:
        zone = db.query(MonitoringZone).filter(MonitoringZone.id == zone_id).first()
        if zone:
            zone_name = zone.name

    alert_type = "critical_speeding" if severity == "critical" else "speed_limit_exceeded"
    reliability_tag = "" if is_reliable else " [Unreliable estimate — verify calibration]"
    alert = Alert(
        alert_type=alert_type,
        severity=severity,
        title=(
            f"Critical Speeding ({estimated_speed_kmh:.1f} km/h)"
            if severity == "critical"
            else f"Speed Limit Exceeded ({estimated_speed_kmh:.1f} km/h)"
        ),
        message=(
            f"{vehicle_class.title()} Track #{tracking_id} at {zone_name} estimated at "
            f"{estimated_speed_kmh:.1f} km/h in a {speed_limit_kmh:.0f} km/h zone "
            f"(+{excess:.1f} km/h).{reliability_tag}"
        ),
        zone_id=zone_id,
        video_id=video_id,
        tracking_id=tracking_id,
        is_read=False,
        is_acknowledged=False,
        is_demo=is_demo,
        created_at=ts,
    )
    db.add(alert)
    return violation
