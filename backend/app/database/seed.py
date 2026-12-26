from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.entities import (
    Alert,
    MonitoringZone,
    SpeedMeasurement,
    SpeedViolation,
    UploadedVideo,
    VehicleDetection,
)
from app.services.risk_engine import recalculate_all_zones
from app.services.settings_service import ensure_default_settings
from app.services.violation_engine import classify_severity


def seed_demo_database(db: Session, force: bool = False) -> bool:
    """
    Populate clearly labeled DEMO DATA so the RuralGuard AI dashboard is
    immediately demonstrable even before a roadside camera video is uploaded.

    All seeded records carry `is_demo=True` so the UI and APIs explicitly
    distinguish demonstration data from real YOLO video-processing results.
    Never fabricates historical accident records (`historical_incidents=None`).
    """
    ensure_default_settings(db)

    if not force and db.query(MonitoringZone).count() > 0:
        return False

    if force:
        db.query(Alert).filter(Alert.is_demo.is_(True)).delete()
        db.query(SpeedViolation).filter(SpeedViolation.is_demo.is_(True)).delete()
        db.query(SpeedMeasurement).filter(SpeedMeasurement.is_demo.is_(True)).delete()
        db.query(VehicleDetection).filter(VehicleDetection.is_demo.is_(True)).delete()
        db.query(UploadedVideo).filter(UploadedVideo.is_demo.is_(True)).delete()
        db.query(MonitoringZone).filter(MonitoringZone.is_demo.is_(True)).delete()
        db.commit()

    rng = random.Random(42)
    now = datetime.now(timezone.utc)

    zone_specs = [
        {
            "name": "NH-48 Village School Crossing",
            "description": "Rural highway segment beside Govt. Higher Secondary School with heavy morning/evening pedestrian crossings.",
            "road_category": "School Zone",
            "speed_limit_kmh": 40.0,
            "status": "active",
            "pedestrian_activity": "very_high",
            "calibration": {
                "method": "homography",
                "src_points": [
                    {"x": 420, "y": 290},
                    {"x": 860, "y": 290},
                    {"x": 1120, "y": 680},
                    {"x": 160, "y": 680},
                ],
                "road_width_meters": 7.5,
                "road_length_meters": 32.0,
                "note": "DEMO calibration profile — field measurement required before deployment.",
            },
        },
        {
            "name": "SH-17 Market Junction",
            "description": "Uncontrolled rural market intersection connecting two feeder village roads with mixed two-wheeler and bus traffic.",
            "road_category": "Village Intersection",
            "speed_limit_kmh": 50.0,
            "status": "active",
            "pedestrian_activity": "high",
            "calibration": {
                "method": "linear_ppm",
                "ref_point_1": {"x": 280, "y": 540},
                "ref_point_2": {"x": 960, "y": 540},
                "ref_distance_meters": 28.0,
                "pixels_per_meter": 24.29,
                "note": "DEMO calibration profile — field measurement required before deployment.",
            },
        },
        {
            "name": "MDR-12 Blind Curve Corridor",
            "description": "Poorly illuminated rural arterial road featuring a sharp bend and limited nighttime visibility.",
            "road_category": "Unlit Rural Bend",
            "speed_limit_kmh": 50.0,
            "status": "active",
            "pedestrian_activity": "medium",
            "calibration": {
                "method": "linear_ppm",
                "ref_point_1": {"x": 300, "y": 500},
                "ref_point_2": {"x": 940, "y": 500},
                "ref_distance_meters": 30.0,
                "pixels_per_meter": 21.33,
                "note": "DEMO calibration profile — field measurement required before deployment.",
            },
        },
        {
            "name": "Kaveri Rural Bridge Approach",
            "description": "Single-carriageway bridge approach where heavy trucks merge alongside agricultural vehicles.",
            "road_category": "Bridge Approach",
            "speed_limit_kmh": 45.0,
            "status": "active",
            "pedestrian_activity": "medium",
            "calibration": {
                "method": "homography",
                "src_points": [
                    {"x": 450, "y": 300},
                    {"x": 830, "y": 300},
                    {"x": 1060, "y": 670},
                    {"x": 220, "y": 670},
                ],
                "road_width_meters": 7.0,
                "road_length_meters": 26.0,
                "note": "DEMO calibration profile — field measurement required before deployment.",
            },
        },
        {
            "name": "NH-66 Outer Highway Straight",
            "description": "Open straight rural highway stretch with moderate pedestrian activity and high freight movement.",
            "road_category": "Rural Highway",
            "speed_limit_kmh": 60.0,
            "status": "active",
            "pedestrian_activity": "low",
            "calibration": {
                "method": "linear_ppm",
                "pixels_per_meter": 18.5,
                "note": "DEMO calibration profile — field measurement required before deployment.",
            },
        },
    ]

    zones: list[MonitoringZone] = []
    for spec in zone_specs:
        zone = MonitoringZone(
            name=spec["name"],
            description=spec["description"],
            road_category=spec["road_category"],
            speed_limit_kmh=spec["speed_limit_kmh"],
            status=spec["status"],
            pedestrian_activity=spec["pedestrian_activity"],
            historical_incidents=None,  # Never fabricate incident history
            calibration_json=json.dumps(spec["calibration"]),
            is_demo=True,
        )
        db.add(zone)
        zones.append(zone)
    db.flush()

    vehicle_classes = ["car", "car", "car", "motorcycle", "motorcycle", "bus", "truck"]

    for z_idx, zone in enumerate(zones):
        cal_dict = json.loads(zone.calibration_json) if zone.calibration_json else {}
        video = UploadedVideo(
            original_filename=f"DEMO_DATASET_{zone.name.lower().replace(' ', '_').replace('-', '_')}.mp4",
            stored_filename=f"demo_placeholder_zone_{zone.id}.mp4",
            processed_filename=None,
            zone_id=zone.id,
            file_size_bytes=0,
            duration_seconds=180.0,
            fps=25.0,
            width=1280,
            height=720,
            total_frames=4500,
            processed_frames=4500,
            status="demo_seeded",
            progress_pct=100.0,
            detection_mode="demo_data",
            model_name="DEMO DATA (not live YOLO)",
            speed_limit_kmh=zone.speed_limit_kmh,
            confidence_threshold=0.35,
            calibration_json=zone.calibration_json,
            is_demo=True,
            created_at=now - timedelta(days=max(0, 5 - z_idx)),
            completed_at=now - timedelta(days=max(0, 5 - z_idx)),
        )
        db.add(video)
        db.flush()

        vehicle_count = rng.randint(24, 38)
        speeds: list[float] = []
        violations_in_zone = 0

        # Skew school zone and market junction slightly higher to showcase meaningful risk ranking
        overspeed_prob = {0: 0.44, 1: 0.36, 2: 0.28, 3: 0.22, 4: 0.16}[z_idx]

        for t_idx in range(1, vehicle_count + 1):
            v_class = rng.choice(vehicle_classes)
            days_ago = rng.randint(0, 6)
            hours_ago = rng.randint(0, 23)
            mins_ago = rng.randint(0, 59)
            event_ts = now - timedelta(days=days_ago, hours=hours_ago, minutes=mins_ago)
            if event_ts > now:
                event_ts = now - timedelta(minutes=rng.randint(5, 180))

            if rng.random() < overspeed_prob:
                excess_roll = rng.uniform(5.0, 36.0)
                est_speed = round(zone.speed_limit_kmh + excess_roll, 1)
            else:
                est_speed = round(max(18.0, zone.speed_limit_kmh - rng.uniform(2.0, 18.0)), 1)

            speeds.append(est_speed)
            duration_s = round(rng.uniform(1.1, 2.8), 2)
            distance_m = round((est_speed / 3.6) * duration_s, 2)

            db.add(
                SpeedMeasurement(
                    video_id=video.id,
                    zone_id=zone.id,
                    tracking_id=1000 * (z_idx + 1) + t_idx,
                    vehicle_class=v_class,
                    estimated_speed_kmh=est_speed,
                    distance_meters=distance_m,
                    duration_seconds=duration_s,
                    sample_count=rng.randint(8, 28),
                    calibration_method=cal_dict.get("method", "linear_ppm"),
                    calibration_json=zone.calibration_json,
                    confidence_score=round(rng.uniform(0.76, 0.94), 2),
                    is_reliable=True,
                    reliability_note="DEMO DATA record for dashboard visualization.",
                    timestamp_sec=round(rng.uniform(2.0, 175.0), 1),
                    is_demo=True,
                    created_at=event_ts,
                )
            )

            db.add(
                VehicleDetection(
                    video_id=video.id,
                    zone_id=zone.id,
                    tracking_id=1000 * (z_idx + 1) + t_idx,
                    vehicle_class=v_class,
                    confidence=round(rng.uniform(0.68, 0.95), 2),
                    frame_number=rng.randint(30, 4200),
                    timestamp_sec=round(rng.uniform(2.0, 175.0), 1),
                    bbox_x1=320.0,
                    bbox_y1=280.0,
                    bbox_x2=460.0,
                    bbox_y2=390.0,
                    centroid_x=390.0,
                    centroid_y=335.0,
                    is_demo=True,
                    created_at=event_ts,
                )
            )

            if est_speed > zone.speed_limit_kmh:
                severity, excess = classify_severity(est_speed, zone.speed_limit_kmh, 10.0, 25.0)
                db.add(
                    SpeedViolation(
                        video_id=video.id,
                        zone_id=zone.id,
                        tracking_id=1000 * (z_idx + 1) + t_idx,
                        vehicle_class=v_class,
                        estimated_speed_kmh=est_speed,
                        speed_limit_kmh=zone.speed_limit_kmh,
                        excess_speed_kmh=excess,
                        severity=severity,
                        calibration_method=cal_dict.get("method", "linear_ppm"),
                        calibration_json=zone.calibration_json,
                        is_reliable=True,
                        evidence_frame_filename=None,
                        detection_timestamp=event_ts,
                        is_demo=True,
                        created_at=event_ts,
                    )
                )
                violations_in_zone += 1

                if violations_in_zone <= 4 or severity == "critical":
                    db.add(
                        Alert(
                            alert_type="critical_speeding" if severity == "critical" else "speed_limit_exceeded",
                            severity=severity,
                            title=(
                                f"[DEMO] Critical Speeding ({est_speed:.1f} km/h)"
                                if severity == "critical"
                                else f"[DEMO] Speed Limit Exceeded ({est_speed:.1f} km/h)"
                            ),
                            message=(
                                f"DEMO DATA: {v_class.title()} Track #{1000 * (z_idx + 1) + t_idx} at "
                                f"{zone.name} estimated at {est_speed:.1f} km/h (limit {zone.speed_limit_kmh:.0f} km/h, "
                                f"+{excess:.1f} km/h)."
                            ),
                            zone_id=zone.id,
                            video_id=video.id,
                            tracking_id=1000 * (z_idx + 1) + t_idx,
                            is_read=severity == "warning" and rng.random() < 0.4,
                            is_acknowledged=False,
                            is_demo=True,
                            created_at=event_ts,
                        )
                    )

        video.vehicles_count = vehicle_count
        video.violations_count = violations_in_zone
        video.avg_speed_kmh = round(sum(speeds) / len(speeds), 1) if speeds else None

    # Add one high-risk traffic pattern alert for realism (labeled DEMO)
    db.add(
        Alert(
            alert_type="high_risk_pattern",
            severity="warning",
            title="[DEMO] High-Risk Pattern Detected",
            message=(
                "DEMO DATA: NH-48 Village School Crossing shows elevated speeding frequency "
                "near peak pedestrian hours. Review speed-calming signage and monitoring intervals."
            ),
            zone_id=zones[0].id,
            video_id=None,
            tracking_id=None,
            is_read=False,
            is_acknowledged=False,
            is_demo=True,
            created_at=now - timedelta(minutes=25),
        )
    )

    db.flush()
    recalculate_all_zones(db)
    db.commit()
    return True
