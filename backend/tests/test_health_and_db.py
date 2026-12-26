from app.database.seed import seed_demo_database
from app.models.entities import MonitoringZone, SpeedViolation, SystemSetting


def test_health_endpoint(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["database_connected"] is True
    assert "ai_model" in body
    assert "prototype_notice" in body


def test_database_seed_and_demo_labeling(test_db):
    seeded = seed_demo_database(test_db, force=True)
    assert seeded is True
    zones = test_db.query(MonitoringZone).all()
    violations = test_db.query(SpeedViolation).all()
    settings_rows = test_db.query(SystemSetting).all()

    assert len(zones) >= 5
    assert all(z.is_demo for z in zones)
    assert all(z.historical_incidents is None for z in zones)
    assert len(violations) > 0
    assert all(v.is_demo for v in violations)
    assert len(settings_rows) >= 6

    # Ensure idempotent re-run when not forced
    assert seed_demo_database(test_db, force=False) is False
