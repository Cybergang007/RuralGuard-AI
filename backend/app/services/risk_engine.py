from __future__ import annotations

import json
from typing import Any

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.entities import MonitoringZone, SpeedMeasurement, SpeedViolation

PEDESTRIAN_SCORE_MAP = {
    "low": 25.0,
    "medium": 50.0,
    "high": 75.0,
    "very_high": 95.0,
}


def compute_risk_score(
    *,
    violation_count: int,
    vehicle_count: int,
    pedestrian_activity: str,
    historical_incidents: int | None,
    critical_violation_count: int = 0,
) -> tuple[float, str, dict[str, Any]]:
    """
    Transparent prototype risk scoring formula (0–100 scale).

    Never fabricates historical accident records: if `historical_incidents` is None,
    that factor is excluded and weights are renormalized transparently across the
    available monitoring indicators.
    """
    speeding_freq = (violation_count / vehicle_count) if vehicle_count > 0 else 0.0
    speeding_freq_score = min(100.0, speeding_freq * 180.0)
    violation_vol_score = min(100.0, (violation_count * 6.0) + (critical_violation_count * 10.0))
    traffic_vol_score = min(100.0, vehicle_count * 2.2)
    pedestrian_score = PEDESTRIAN_SCORE_MAP.get(pedestrian_activity, 50.0)

    weights = {
        "speeding_frequency": 0.35,
        "violation_volume": 0.25,
        "traffic_volume": 0.15,
        "pedestrian_activity": 0.15,
    }
    components: dict[str, float] = {
        "speeding_frequency": round(speeding_freq_score, 1),
        "violation_volume": round(violation_vol_score, 1),
        "traffic_volume": round(traffic_vol_score, 1),
        "pedestrian_activity": round(pedestrian_score, 1),
    }

    if historical_incidents is not None:
        incident_score = min(100.0, historical_incidents * 18.0)
        weights["historical_incidents"] = 0.10
        components["historical_incidents"] = round(incident_score, 1)
    else:
        # Renormalize cleanly without fabricating accident history
        total_w = sum(weights.values())
        weights = {k: v / total_w for k, v in weights.items()}

    score = sum(components[k] * weights[k] for k in weights)
    score = round(max(0.0, min(100.0, score)), 1)

    if score >= 70.0:
        level = "critical"
    elif score >= 50.0:
        level = "high"
    elif score >= 28.0:
        level = "medium"
    else:
        level = "low"

    factors = {
        "components": components,
        "weights": {k: round(v, 3) for k, v in weights.items()},
        "raw_indicators": {
            "vehicle_count": vehicle_count,
            "violation_count": violation_count,
            "critical_violation_count": critical_violation_count,
            "speeding_frequency_pct": round(speeding_freq * 100.0, 1),
            "pedestrian_activity": pedestrian_activity,
            "historical_incidents_provided": historical_incidents is not None,
            "historical_incidents": historical_incidents,
        },
        "disclaimer": (
            "Prototype risk estimate based on available monitoring indicators. "
            "No fabricated accident history is used."
            if historical_incidents is None
            else "Prototype risk estimate combining monitoring indicators and operator-supplied incident count."
        ),
    }
    return score, level, factors


def recalculate_zone_risk(db: Session, zone: MonitoringZone) -> MonitoringZone:
    """Recompute and persist risk score and factors for a MonitoringZone."""
    vehicle_count = (
        db.query(func.count(SpeedMeasurement.id))
        .filter(SpeedMeasurement.zone_id == zone.id)
        .scalar()
        or 0
    )
    violation_count = (
        db.query(func.count(SpeedViolation.id))
        .filter(SpeedViolation.zone_id == zone.id)
        .scalar()
        or 0
    )
    critical_count = (
        db.query(func.count(SpeedViolation.id))
        .filter(SpeedViolation.zone_id == zone.id, SpeedViolation.severity == "critical")
        .scalar()
        or 0
    )

    score, level, factors = compute_risk_score(
        violation_count=int(violation_count),
        vehicle_count=int(vehicle_count),
        pedestrian_activity=zone.pedestrian_activity,
        historical_incidents=zone.historical_incidents,
        critical_violation_count=int(critical_count),
    )
    zone.risk_score = score
    zone.risk_level = level
    zone.risk_factors_json = json.dumps(factors)
    return zone


def recalculate_all_zones(db: Session) -> None:
    zones = db.query(MonitoringZone).all()
    for zone in zones:
        recalculate_zone_risk(db, zone)
    db.flush()
