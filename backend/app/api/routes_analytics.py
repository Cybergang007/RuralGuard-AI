from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.entities import MonitoringZone, SpeedMeasurement, SpeedViolation

router = APIRouter(prefix="/analytics", tags=["Analytics"])


def _parse_date(date_str: str | None) -> datetime | None:
    if not date_str:
        return None
    try:
        return datetime.fromisoformat(date_str).replace(tzinfo=timezone.utc)
    except ValueError:
        return None


@router.get("/overview")
def get_analytics_overview(
    zone_id: int | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    data_source: str = Query(default="all", pattern="^(all|real|demo)$"),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Comprehensive traffic safety analytics computed from database records."""
    m_q = db.query(SpeedMeasurement)
    v_q = db.query(SpeedViolation)

    if zone_id is not None:
        m_q = m_q.filter(SpeedMeasurement.zone_id == zone_id)
        v_q = v_q.filter(SpeedViolation.zone_id == zone_id)
    if data_source == "real":
        m_q = m_q.filter(SpeedMeasurement.is_demo.is_(False))
        v_q = v_q.filter(SpeedViolation.is_demo.is_(False))
    elif data_source == "demo":
        m_q = m_q.filter(SpeedMeasurement.is_demo.is_(True))
        v_q = v_q.filter(SpeedViolation.is_demo.is_(True))

    dt_start = _parse_date(start_date)
    dt_end = _parse_date(end_date)
    if dt_start:
        m_q = m_q.filter(SpeedMeasurement.created_at >= dt_start)
        v_q = v_q.filter(SpeedViolation.detection_timestamp >= dt_start)
    if dt_end:
        m_q = m_q.filter(SpeedMeasurement.created_at <= dt_end)
        v_q = v_q.filter(SpeedViolation.detection_timestamp <= dt_end)

    measurements = m_q.all()
    violations = v_q.all()
    zones = db.query(MonitoringZone).all()
    zone_map = {z.id: z for z in zones}

    total_vehicles = len(measurements)
    total_violations = len(violations)
    speeds = [m.estimated_speed_kmh for m in measurements if m.is_reliable]
    avg_speed = round(sum(speeds) / len(speeds), 1) if speeds else 0.0
    max_speed = round(max(speeds), 1) if speeds else 0.0
    violation_pct = round((total_violations / total_vehicles) * 100.0, 1) if total_vehicles else 0.0

    class_counts = Counter(m.vehicle_class for m in measurements)
    class_distribution = [
        {
            "vehicle_class": cls.title(),
            "count": count,
            "percentage": round((count / total_vehicles) * 100.0, 1) if total_vehicles else 0.0,
        }
        for cls, count in class_counts.most_common()
    ]

    # Violations by hour of day (0-23)
    hourly_map: dict[int, dict[str, int]] = {h: {"warning": 0, "critical": 0} for h in range(24)}
    for v in violations:
        hour = v.detection_timestamp.hour
        if v.severity == "critical":
            hourly_map[hour]["critical"] += 1
        else:
            hourly_map[hour]["warning"] += 1
    violations_by_hour = [
        {
            "hour": f"{h:02d}:00",
            "warning": hourly_map[h]["warning"],
            "critical": hourly_map[h]["critical"],
            "total": hourly_map[h]["warning"] + hourly_map[h]["critical"],
        }
        for h in range(24)
    ]

    # Speed distribution histogram (aligned with dashboard/trends buckets)
    bins = [
        ("0-30", 0, 30),
        ("31-45", 30, 45),
        ("46-60", 45, 60),
        ("61-75", 60, 75),
        ("76-90", 75, 90),
        ("90+", 90, 999),
    ]
    speed_dist = []
    for label, low, high in bins:
        cnt = sum(1 for m in measurements if low < m.estimated_speed_kmh <= high or (low == 0 and m.estimated_speed_kmh == 0))
        speed_dist.append({"range": label, "count": cnt})

    # Zone comparison
    zone_veh = Counter(m.zone_id for m in measurements)
    zone_viol = Counter(v.zone_id for v in violations)
    zone_speeds: dict[int | None, list[float]] = defaultdict(list)
    for m in measurements:
        zone_speeds[m.zone_id].append(m.estimated_speed_kmh)

    zone_comparison = []
    for z in sorted(zones, key=lambda item: item.risk_score, reverse=True):
        if zone_id is not None and z.id != zone_id:
            continue
        zv = zone_veh.get(z.id, 0)
        zvio = zone_viol.get(z.id, 0)
        zs = zone_speeds.get(z.id, [])
        zone_comparison.append(
            {
                "zone_id": z.id,
                "zone_name": z.name,
                "speed_limit_kmh": z.speed_limit_kmh,
                "risk_score": z.risk_score,
                "risk_level": z.risk_level,
                "vehicles": zv,
                "violations": zvio,
                "violation_rate_pct": round((zvio / zv) * 100.0, 1) if zv else 0.0,
                "avg_speed_kmh": round(sum(zs) / len(zs), 1) if zs else 0.0,
                "is_demo": z.is_demo,
            }
        )

    # Historical daily trends
    daily_veh: dict[str, int] = defaultdict(int)
    daily_vio: dict[str, int] = defaultdict(int)
    daily_spd: dict[str, list[float]] = defaultdict(list)
    for m in measurements:
        key = m.created_at.strftime("%Y-%m-%d")
        daily_veh[key] += 1
        daily_spd[key].append(m.estimated_speed_kmh)
    for v in violations:
        key = v.detection_timestamp.strftime("%Y-%m-%d")
        daily_vio[key] += 1

    historical_trends = [
        {
            "date": d,
            "vehicles": daily_veh[d],
            "violations": daily_vio[d],
            "avg_speed_kmh": round(sum(daily_spd[d]) / len(daily_spd[d]), 1) if daily_spd[d] else 0.0,
        }
        for d in sorted(set(daily_veh.keys()) | set(daily_vio.keys()))
    ]

    demo_count = sum(1 for m in measurements if m.is_demo)
    real_count = total_vehicles - demo_count

    return {
        "data_source": data_source,
        "contains_demo_data": demo_count > 0,
        "real_records_count": real_count,
        "demo_records_count": demo_count,
        "summary": {
            "total_vehicles_detected": total_vehicles,
            "total_violations": total_violations,
            "average_estimated_speed_kmh": avg_speed,
            "max_estimated_speed_kmh": max_speed,
            "speed_violation_pct": violation_pct,
        },
        "class_distribution": class_distribution,
        "violations_by_hour": violations_by_hour,
        "speed_distribution": speed_dist,
        "zone_comparison": zone_comparison,
        "historical_trends": historical_trends,
    }
