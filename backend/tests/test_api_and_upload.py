import io

from app.database.seed import seed_demo_database


def test_upload_rejects_invalid_extension(client):
    fake_file = io.BytesIO(b"not a video")
    resp = client.post(
        "/api/videos/upload",
        files={"file": ("script.exe", fake_file, "application/octet-stream")},
    )
    assert resp.status_code == 400
    assert "Unsupported video format" in resp.json()["detail"]


def test_upload_rejects_empty_file(client):
    resp = client.post(
        "/api/videos/upload",
        files={"file": ("empty.mp4", io.BytesIO(b""), "video/mp4")},
    )
    assert resp.status_code == 400


def test_not_found_and_validation_errors(client):
    assert client.get("/api/videos/99999").status_code == 404
    assert client.get("/api/violations/99999").status_code == 404
    assert client.put("/api/alerts/99999/acknowledge").status_code == 404


def test_zones_settings_dashboard_analytics_flow(client, test_db):
    seed_demo_database(test_db, force=True)

    # Create a zone
    z_resp = client.post(
        "/api/risk-zones",
        json={
            "name": "Panchayat School Gate",
            "description": "Rural primary school road crossing",
            "road_category": "School Zone",
            "speed_limit_kmh": 35,
            "pedestrian_activity": "very_high",
        },
    )
    assert z_resp.status_code == 201
    zone_id = z_resp.json()["id"]

    # Update zone speed limit
    upd = client.put(f"/api/risk-zones/{zone_id}", json={"speed_limit_kmh": 30})
    assert upd.status_code == 200
    assert upd.json()["speed_limit_kmh"] == 30

    # Dashboard & analytics endpoints
    summary = client.get("/api/dashboard/summary")
    assert summary.status_code == 200
    assert summary.json()["contains_demo_data"] is True
    assert summary.json()["kpis"]["vehicles_detected"] > 0

    trends = client.get("/api/dashboard/trends")
    assert trends.status_code == 200
    assert len(trends.json()["high_risk_zones"]) > 0

    analytics = client.get("/api/analytics/overview")
    assert analytics.status_code == 200
    assert analytics.json()["summary"]["total_vehicles_detected"] > 0

    # Update setting and verify persistence
    s_upd = client.put("/api/settings", json={"settings": {"default_speed_limit_kmh": 45}})
    assert s_upd.status_code == 200
    settings_map = {item["key"]: item["value"] for item in s_upd.json()}
    assert settings_map["default_speed_limit_kmh"] == 45.0

    # Unknown setting key rejected
    bad_s = client.put("/api/settings", json={"settings": {"nonexistent_key": 1}})
    assert bad_s.status_code == 400

    # CSV export endpoint
    csv_resp = client.get("/api/reports/export?format=csv")
    assert csv_resp.status_code == 200
    assert "Estimated Speed (km/h)" in csv_resp.text
