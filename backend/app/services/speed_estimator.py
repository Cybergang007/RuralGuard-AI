from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from typing import Any

import cv2
import numpy as np


MIN_RELIABLE_SAMPLES = 4
MIN_DURATION_SECONDS = 0.20
MIN_DISTANCE_METERS = 0.40
MIN_REALISTIC_SPEED_KMH = 2.0
MAX_REALISTIC_SPEED_KMH = 190.0
MAX_VARIANCE_RATIO = 0.65  # std / median threshold for erratic jumps


@dataclass
class TrackPoint:
    frame_number: int
    timestamp_sec: float
    x: float
    y: float
    vehicle_class: str


@dataclass
class SpeedEstimateResult:
    tracking_id: int
    vehicle_class: str
    estimated_speed_kmh: float
    distance_meters: float
    duration_seconds: float
    sample_count: int
    calibration_method: str
    confidence_score: float
    is_reliable: bool
    reliability_note: str
    timestamp_sec: float
    calibration_snapshot: dict[str, Any] = field(default_factory=dict)


class CalibratedSpeedEstimator:
    """
    Estimates vehicle speed in km/h from tracked pixel centroids using explicit
    camera calibration (either linear known-distance pixels-per-meter or
    4-point perspective-aware road-plane homography).

    IMPORTANT:
    - Never interprets raw pixels as meters.
    - Flags unreliable estimates instead of returning misleading values.
    - Outputs estimated speed for decision-support, not certified enforcement.
    """

    def __init__(self, calibration: dict[str, Any] | None = None) -> None:
        self.raw_calibration: dict[str, Any] = dict(calibration or {})
        self.method: str = self.raw_calibration.get("method", "linear_ppm")
        self.pixels_per_meter: float | None = None
        self.homography_matrix: np.ndarray | None = None
        self.is_calibrated: bool = False
        self.calibration_error: str | None = None

        self._init_calibration()

    def _init_calibration(self) -> None:
        if self.method == "homography":
            src = self.raw_calibration.get("src_points")
            road_w = self.raw_calibration.get("road_width_meters")
            road_l = self.raw_calibration.get("road_length_meters")
            if not src or len(src) != 4 or not road_w or not road_l:
                self.calibration_error = (
                    "Homography calibration requires 4 source points, road_width_meters, and road_length_meters."
                )
                return
            try:
                src_arr = np.array([[float(p["x"]), float(p["y"])] for p in src], dtype=np.float32)
                w = float(road_w)
                l = float(road_l)
                if w <= 0 or l <= 0:
                    raise ValueError("Road dimensions must be positive.")
                dst_arr = np.array([[0.0, 0.0], [w, 0.0], [w, l], [0.0, l]], dtype=np.float32)
                area = abs(cv2.contourArea(src_arr))
                if area < 100.0:
                    raise ValueError("Calibration quadrilateral area is too small or degenerate.")
                self.homography_matrix = cv2.getPerspectiveTransform(src_arr, dst_arr)
                self.is_calibrated = True
                return
            except Exception as exc:
                self.calibration_error = f"Invalid homography calibration: {exc}"
                return

        # Default: linear_ppm derived either from reference line segment or explicit value
        p1 = self.raw_calibration.get("ref_point_1")
        p2 = self.raw_calibration.get("ref_point_2")
        ref_dist = self.raw_calibration.get("ref_distance_meters")
        explicit_ppm = self.raw_calibration.get("pixels_per_meter")

        if p1 and p2 and ref_dist:
            try:
                dx = float(p2["x"]) - float(p1["x"])
                dy = float(p2["y"]) - float(p1["y"])
                pixel_dist = math.hypot(dx, dy)
                real_dist = float(ref_dist)
                if pixel_dist < 5.0 or real_dist <= 0:
                    raise ValueError("Reference segment length must be >= 5 px and distance > 0 m.")
                self.pixels_per_meter = pixel_dist / real_dist
                self.raw_calibration["pixels_per_meter"] = round(self.pixels_per_meter, 4)
                self.is_calibrated = True
                return
            except Exception as exc:
                self.calibration_error = f"Invalid reference line calibration: {exc}"
                return

        if explicit_ppm is not None:
            try:
                ppm = float(explicit_ppm)
                if ppm <= 0:
                    raise ValueError("pixels_per_meter must be greater than zero.")
                self.pixels_per_meter = ppm
                self.is_calibrated = True
                return
            except Exception as exc:
                self.calibration_error = f"Invalid pixels_per_meter value: {exc}"
                return

        self.calibration_error = (
            "No valid camera calibration provided. Configure a known road distance or 4-point homography."
        )

    def to_world_meters(self, x: float, y: float) -> tuple[float, float]:
        """Convert image pixel coordinates (x, y) into world-plane meters."""
        if not self.is_calibrated:
            raise ValueError(self.calibration_error or "Speed estimator is not calibrated.")

        if self.method == "homography" and self.homography_matrix is not None:
            pt = np.array([[[float(x), float(y)]]], dtype=np.float32)
            transformed = cv2.perspectiveTransform(pt, self.homography_matrix)
            return float(transformed[0, 0, 0]), float(transformed[0, 0, 1])

        assert self.pixels_per_meter is not None
        return float(x) / self.pixels_per_meter, float(y) / self.pixels_per_meter

    @staticmethod
    def calculate_speed_kmh(distance_meters: float, duration_seconds: float) -> float:
        """Compute speed using Speed (km/h) = Distance (m) / Time (s) * 3.6."""
        if duration_seconds <= 0:
            raise ValueError("duration_seconds must be positive")
        if distance_meters < 0:
            raise ValueError("distance_meters cannot be negative")
        return (distance_meters / duration_seconds) * 3.6

    def estimate_track_speed(
        self,
        tracking_id: int,
        points: list[TrackPoint],
        fps: float,
    ) -> SpeedEstimateResult | None:
        """Estimate speed for a single tracked vehicle across observed frame centroids."""
        if not points:
            return None

        ordered = sorted(points, key=lambda p: p.frame_number)
        vehicle_class = ordered[-1].vehicle_class
        last_ts = ordered[-1].timestamp_sec

        if not self.is_calibrated:
            return SpeedEstimateResult(
                tracking_id=tracking_id,
                vehicle_class=vehicle_class,
                estimated_speed_kmh=0.0,
                distance_meters=0.0,
                duration_seconds=0.0,
                sample_count=len(ordered),
                calibration_method=self.method,
                confidence_score=0.0,
                is_reliable=False,
                reliability_note=self.calibration_error or "Camera not calibrated.",
                timestamp_sec=last_ts,
                calibration_snapshot=self.raw_calibration,
            )

        if len(ordered) < 2 or fps <= 0:
            return None

        # Ensure timestamps align with video FPS when needed
        world_pts: list[tuple[float, float, float]] = []
        for p in ordered:
            ts = p.timestamp_sec if p.timestamp_sec >= 0 else (p.frame_number / fps)
            wx, wy = self.to_world_meters(p.x, p.y)
            world_pts.append((ts, wx, wy))

        total_duration = world_pts[-1][0] - world_pts[0][0]
        if total_duration <= 0:
            return None

        # Direct displacement from first to last position
        direct_distance = math.hypot(
            world_pts[-1][1] - world_pts[0][1],
            world_pts[-1][2] - world_pts[0][2],
        )

        # Pairwise segment speeds using step size to smooth jitter
        segment_speeds: list[float] = []
        step = max(1, min(3, len(world_pts) // 4))
        for idx in range(step, len(world_pts)):
            t0, x0, y0 = world_pts[idx - step]
            t1, x1, y1 = world_pts[idx]
            dt = t1 - t0
            if dt <= 0.01:
                continue
            dist = math.hypot(x1 - x0, y1 - y0)
            seg_speed = self.calculate_speed_kmh(dist, dt)
            segment_speeds.append(seg_speed)

        if not segment_speeds:
            return None

        median_seg_speed = float(np.median(segment_speeds))
        direct_speed = self.calculate_speed_kmh(direct_distance, total_duration)

        # Blend robust median and straight-line speed to reject jitter while preserving true travel
        estimated_speed = (0.6 * direct_speed) + (0.4 * median_seg_speed)

        notes: list[str] = []
        is_reliable = True
        confidence = 0.90 if self.method == "homography" else 0.72

        if len(ordered) < MIN_RELIABLE_SAMPLES:
            is_reliable = False
            confidence -= 0.35
            notes.append(f"Too few tracked frames ({len(ordered)} < {MIN_RELIABLE_SAMPLES}).")

        if total_duration < MIN_DURATION_SECONDS:
            is_reliable = False
            confidence -= 0.30
            notes.append(f"Observation duration too short ({total_duration:.2f}s).")

        if direct_distance < MIN_DISTANCE_METERS:
            is_reliable = False
            confidence -= 0.30
            notes.append(f"Displacement too small ({direct_distance:.2f}m); possible stationary object.")

        if estimated_speed < MIN_REALISTIC_SPEED_KMH:
            is_reliable = False
            confidence -= 0.25
            notes.append("Estimated speed below movement threshold (< 2 km/h).")

        if estimated_speed > MAX_REALISTIC_SPEED_KMH:
            is_reliable = False
            confidence -= 0.45
            notes.append(
                f"Estimated speed ({estimated_speed:.1f} km/h) exceeds realistic rural ceiling; check calibration."
            )

        if len(segment_speeds) >= 3 and median_seg_speed > 5.0:
            spread_ratio = float(np.std(segment_speeds)) / median_seg_speed
            if spread_ratio > MAX_VARIANCE_RATIO:
                is_reliable = False
                confidence -= 0.25
                notes.append("High frame-to-frame speed variance (perspective distortion or tracking jump).")

        if not notes:
            method_label = "4-point homography" if self.method == "homography" else "linear px/m"
            notes.append(f"Estimated via {method_label}. Field validation required before enforcement use.")

        return SpeedEstimateResult(
            tracking_id=tracking_id,
            vehicle_class=vehicle_class,
            estimated_speed_kmh=round(estimated_speed, 2),
            distance_meters=round(direct_distance, 2),
            duration_seconds=round(total_duration, 3),
            sample_count=len(ordered),
            calibration_method=self.method,
            confidence_score=round(max(0.05, min(0.98, confidence)), 2),
            is_reliable=is_reliable,
            reliability_note=" ".join(notes),
            timestamp_sec=round(last_ts, 3),
            calibration_snapshot=self.raw_calibration,
        )

    def serialization_json(self) -> str:
        return json.dumps(self.raw_calibration)


class SpeedTrackerBuffer:
    """Maintains centroid history per persistent tracking ID during video processing."""

    def __init__(self, max_points_per_track: int = 120) -> None:
        self.max_points = max_points_per_track
        self._tracks: dict[int, list[TrackPoint]] = {}

    def record(self, tracking_id: int, point: TrackPoint) -> None:
        bucket = self._tracks.setdefault(tracking_id, [])
        bucket.append(point)
        if len(bucket) > self.max_points:
            del bucket[: len(bucket) - self.max_points]

    def get(self, tracking_id: int) -> list[TrackPoint]:
        return self._tracks.get(tracking_id, [])

    def items(self):
        return self._tracks.items()
