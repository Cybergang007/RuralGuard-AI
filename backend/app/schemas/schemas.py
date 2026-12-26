from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


# ---------------------------------------------------------------------------
# Calibration
# ---------------------------------------------------------------------------

class Point2D(BaseModel):
    x: float = Field(..., ge=0)
    y: float = Field(..., ge=0)


class CalibrationConfig(BaseModel):
    """Calibration configuration for translating pixel coordinates to meters."""

    method: Literal["linear_ppm", "homography"] = "linear_ppm"

    # Linear known-distance reference line mode
    pixels_per_meter: float | None = Field(default=None, gt=0, le=5000)
    ref_point_1: Point2D | None = None
    ref_point_2: Point2D | None = None
    ref_distance_meters: float | None = Field(default=None, gt=0, le=500)

    # 4-point perspective-aware road plane homography mode
    # Order: top-left, top-right, bottom-right, bottom-left on the video frame
    src_points: list[Point2D] | None = None
    road_width_meters: float | None = Field(default=None, gt=0, le=100)
    road_length_meters: float | None = Field(default=None, gt=0, le=500)

    note: str = Field(
        default="Prototype calibration. Field validation required before real-world deployment.",
        max_length=250,
    )

    @field_validator("src_points")
    @classmethod
    def check_src_points(cls, value: list[Point2D] | None):
        if value is not None and len(value) != 4:
            raise ValueError("homography calibration requires exactly 4 source points")
        return value


# ---------------------------------------------------------------------------
# Monitoring Zones / Risk Zones
# ---------------------------------------------------------------------------

class MonitoringZoneBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    description: str = Field(default="", max_length=1000)
    road_category: str = Field(default="Rural Highway", max_length=60)
    speed_limit_kmh: float = Field(default=50.0, gt=5, le=200)
    status: Literal["active", "maintenance", "inactive"] = "active"
    pedestrian_activity: Literal["low", "medium", "high", "very_high"] = "medium"
    historical_incidents: int | None = Field(default=None, ge=0)
    calibration: CalibrationConfig | None = None


class MonitoringZoneCreate(MonitoringZoneBase):
    pass


class MonitoringZoneUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    road_category: str | None = Field(default=None, max_length=60)
    speed_limit_kmh: float | None = Field(default=None, gt=5, le=200)
    status: Literal["active", "maintenance", "inactive"] | None = None
    pedestrian_activity: Literal["low", "medium", "high", "very_high"] | None = None
    historical_incidents: int | None = Field(default=None, ge=0)
    calibration: CalibrationConfig | None = None


class MonitoringZoneOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    road_category: str
    speed_limit_kmh: float
    status: str
    pedestrian_activity: str
    historical_incidents: int | None
    calibration: dict[str, Any] | None = None
    risk_score: float
    risk_level: str
    risk_factors: dict[str, Any] | None = None
    total_vehicles: int = 0
    total_violations: int = 0
    avg_speed_kmh: float | None = None
    is_demo: bool
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# Videos
# ---------------------------------------------------------------------------

class VideoProcessRequest(BaseModel):
    zone_id: int | None = None
    speed_limit_kmh: float | None = Field(default=None, gt=5, le=200)
    confidence_threshold: float | None = Field(default=None, ge=0.1, le=0.95)
    target_fps: int | None = Field(default=None, ge=1, le=60)
    calibration: CalibrationConfig | None = None


class VideoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True, protected_namespaces=())

    id: int
    original_filename: str
    stored_filename: str
    processed_filename: str | None
    zone_id: int | None
    zone_name: str | None = None
    file_size_bytes: int
    duration_seconds: float | None
    fps: float | None
    width: int | None
    height: int | None
    total_frames: int
    processed_frames: int
    status: str
    progress_pct: float
    detection_mode: str
    model_name: str | None
    speed_limit_kmh: float
    confidence_threshold: float
    calibration: dict[str, Any] | None = None
    vehicles_count: int
    violations_count: int
    avg_speed_kmh: float | None
    error_message: str | None
    is_demo: bool
    created_at: datetime
    completed_at: datetime | None
    raw_video_url: str | None = None
    processed_video_url: str | None = None


class VideoStatusOut(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    id: int
    status: str
    progress_pct: float
    processed_frames: int
    total_frames: int
    detection_mode: str
    model_name: str | None
    vehicles_count: int
    violations_count: int
    avg_speed_kmh: float | None
    error_message: str | None
    processed_video_url: str | None = None


# ---------------------------------------------------------------------------
# Detections, Measurements, Violations
# ---------------------------------------------------------------------------

class VehicleDetectionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    video_id: int
    zone_id: int | None
    tracking_id: int
    vehicle_class: str
    confidence: float
    frame_number: int
    timestamp_sec: float
    bbox_x1: float
    bbox_y1: float
    bbox_x2: float
    bbox_y2: float
    centroid_x: float
    centroid_y: float
    is_demo: bool
    created_at: datetime


class SpeedMeasurementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    video_id: int
    zone_id: int | None
    tracking_id: int
    vehicle_class: str
    estimated_speed_kmh: float
    distance_meters: float
    duration_seconds: float
    sample_count: int
    calibration_method: str
    calibration: dict[str, Any] | None = None
    confidence_score: float
    is_reliable: bool
    reliability_note: str
    timestamp_sec: float
    is_demo: bool
    created_at: datetime


class SpeedViolationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    video_id: int
    zone_id: int | None
    zone_name: str | None = None
    tracking_id: int
    vehicle_class: str
    estimated_speed_kmh: float
    speed_limit_kmh: float
    excess_speed_kmh: float
    severity: str
    calibration_method: str
    calibration: dict[str, Any] | None = None
    is_reliable: bool
    evidence_frame_filename: str | None
    evidence_frame_url: str | None = None
    detection_timestamp: datetime
    is_demo: bool
    created_at: datetime


# ---------------------------------------------------------------------------
# Alerts
# ---------------------------------------------------------------------------

class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    alert_type: str
    severity: str
    title: str
    message: str
    zone_id: int | None
    zone_name: str | None = None
    video_id: int | None
    tracking_id: int | None
    is_read: bool
    is_acknowledged: bool
    acknowledged_at: datetime | None
    is_demo: bool
    created_at: datetime


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

class SettingItemOut(BaseModel):
    key: str
    value: Any
    raw_value: str
    value_type: str
    description: str
    updated_at: datetime


class SettingsUpdateRequest(BaseModel):
    settings: dict[str, Any]
