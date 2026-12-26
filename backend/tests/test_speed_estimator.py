import pytest

from app.services.speed_estimator import CalibratedSpeedEstimator, TrackPoint


def test_speed_formula_exact():
    # 50 meters in 3.6 seconds == 50 km/h
    assert CalibratedSpeedEstimator.calculate_speed_kmh(50.0, 3.6) == pytest.approx(50.0, rel=1e-4)
    # 20 meters in 1.0 second == 72 km/h
    assert CalibratedSpeedEstimator.calculate_speed_kmh(20.0, 1.0) == pytest.approx(72.0, rel=1e-4)

    with pytest.raises(ValueError):
        CalibratedSpeedEstimator.calculate_speed_kmh(10.0, 0.0)


def test_linear_calibration_reference_line():
    # 200 px reference line representing 10 m -> 20 px/m
    estimator = CalibratedSpeedEstimator(
        {
            "method": "linear_ppm",
            "ref_point_1": {"x": 100, "y": 400},
            "ref_point_2": {"x": 300, "y": 400},
            "ref_distance_meters": 10.0,
        }
    )
    assert estimator.is_calibrated is True
    assert estimator.pixels_per_meter == pytest.approx(20.0, rel=1e-3)

    # Vehicle moves 20 px/frame at 10 fps = 200 px/s = 10 m/s = 36 km/h
    pts = [
        TrackPoint(frame_number=i, timestamp_sec=i / 10.0, x=100.0 + i * 20.0, y=400.0, vehicle_class="car")
        for i in range(10)
    ]
    res = estimator.estimate_track_speed(tracking_id=7, points=pts, fps=10.0)
    assert res is not None
    assert res.is_reliable is True
    assert res.estimated_speed_kmh == pytest.approx(36.0, abs=1.0)
    assert res.distance_meters == pytest.approx(9.0, abs=0.2)


def test_homography_perspective_calibration():
    estimator = CalibratedSpeedEstimator(
        {
            "method": "homography",
            "src_points": [
                {"x": 200, "y": 100},
                {"x": 600, "y": 100},
                {"x": 600, "y": 500},
                {"x": 200, "y": 500},
            ],
            "road_width_meters": 10.0,
            "road_length_meters": 40.0,
        }
    )
    assert estimator.is_calibrated is True
    # Moving 400 px vertically maps to 40 m; in 2.0 seconds -> 20 m/s = 72 km/h
    pts = [
        TrackPoint(frame_number=i, timestamp_sec=i * 0.25, x=400.0, y=100.0 + i * 50.0, vehicle_class="bus")
        for i in range(9)
    ]
    res = estimator.estimate_track_speed(tracking_id=12, points=pts, fps=4.0)
    assert res is not None
    assert res.is_reliable is True
    assert res.estimated_speed_kmh == pytest.approx(72.0, abs=1.5)


def test_unreliable_estimates_are_flagged():
    estimator = CalibratedSpeedEstimator({"method": "linear_ppm", "pixels_per_meter": 20.0})

    # Too few frames
    short_pts = [
        TrackPoint(frame_number=0, timestamp_sec=0.0, x=100.0, y=100.0, vehicle_class="car"),
        TrackPoint(frame_number=1, timestamp_sec=0.05, x=120.0, y=100.0, vehicle_class="car"),
    ]
    res = estimator.estimate_track_speed(1, short_pts, fps=20.0)
    assert res is not None
    assert res.is_reliable is False

    # Missing calibration
    uncalibrated = CalibratedSpeedEstimator({})
    assert uncalibrated.is_calibrated is False
    bad = uncalibrated.estimate_track_speed(2, short_pts, fps=20.0)
    assert bad is not None
    assert bad.is_reliable is False
    assert bad.estimated_speed_kmh == 0.0
