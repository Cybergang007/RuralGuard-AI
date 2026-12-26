from app.models.entities import Alert, MonitoringZone, SpeedViolation, UploadedVideo
from app.services.risk_engine import compute_risk_score
from app.services.violation_engine import (
    classify_severity,
    is_speed_violation,
    record_violation_if_needed,
)


def test_speed_limit_and_severity_classification():
    assert is_speed_violation(50.0, 50.0) is False
    assert is_speed_violation(50.1, 50.0) is True

    assert classify_severity(48.0, 50.0, 10.0, 25.0) == ("normal", 0.0)
    assert classify_severity(58.0, 50.0, 10.0, 25.0) == ("warning", 8.0)
    assert classify_severity(72.0, 50.0, 10.0, 25.0) == ("warning", 22.0)
    assert classify_severity(75.0, 50.0, 10.0, 25.0) == ("critical", 25.0)


def test_duplicate_violation_prevention(test_db):
    zone = MonitoringZone(name="Test Rural Crossing", speed_limit_kmh=50.0, is_demo=False)
    test_db.add(zone)
    test_db.flush()

    video = UploadedVideo(
        original_filename="test.mp4",
        stored_filename="test_unique_1.mp4",
        zone_id=zone.id,
        speed_limit_kmh=50.0,
        status="processing",
        is_demo=False,
    )
    test_db.add(video)
    test_db.flush()

    first = record_violation_if_needed(
        test_db,
        video_id=video.id,
        zone_id=zone.id,
        tracking_id=42,
        vehicle_class="car",
        estimated_speed_kmh=72.0,
        speed_limit_kmh=50.0,
        warning_excess_kmh=10.0,
        critical_excess_kmh=25.0,
    )
    test_db.commit()
    assert first is not None
    assert first.excess_speed_kmh == 22.0
    assert first.severity == "warning"

    # Attempt duplicate for same video + tracking_id
    dup = record_violation_if_needed(
        test_db,
        video_id=video.id,
        zone_id=zone.id,
        tracking_id=42,
        vehicle_class="car",
        estimated_speed_kmh=76.0,
        speed_limit_kmh=50.0,
    )
    assert dup is None
    assert test_db.query(SpeedViolation).count() == 1
    assert test_db.query(Alert).count() == 1


def test_transparent_risk_scoring_without_fabricated_incidents():
    score, level, factors = compute_risk_score(
        violation_count=10,
        vehicle_count=20,
        pedestrian_activity="high",
        historical_incidents=None,
        critical_violation_count=3,
    )
    assert 0 <= score <= 100
    assert level in {"low", "medium", "high", "critical"}
    assert "historical_incidents" not in factors["components"]
    assert factors["raw_indicators"]["historical_incidents_provided"] is False
