from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class MonitoringZone(Base):
    __tablename__ = "monitoring_zones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    road_category: Mapped[str] = mapped_column(String(60), default="Rural Highway", nullable=False)
    speed_limit_kmh: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="active", nullable=False)
    pedestrian_activity: Mapped[str] = mapped_column(String(20), default="medium", nullable=False)
    historical_incidents: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)
    calibration_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    risk_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    risk_level: Mapped[str] = mapped_column(String(20), default="low", nullable=False)
    risk_factors_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    videos: Mapped[list[UploadedVideo]] = relationship("UploadedVideo", back_populates="zone")
    violations: Mapped[list[SpeedViolation]] = relationship("SpeedViolation", back_populates="zone")
    alerts: Mapped[list[Alert]] = relationship("Alert", back_populates="zone")


class UploadedVideo(Base):
    __tablename__ = "uploaded_videos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    processed_filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    zone_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("monitoring_zones.id", ondelete="SET NULL"), nullable=True, index=True
    )
    file_size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    duration_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)
    fps: Mapped[float | None] = mapped_column(Float, nullable=True)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_frames: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    processed_frames: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="uploaded", nullable=False, index=True)
    progress_pct: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    detection_mode: Mapped[str] = mapped_column(String(40), default="yolo_pending", nullable=False)
    model_name: Mapped[str | None] = mapped_column(String(80), nullable=True)
    speed_limit_kmh: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    confidence_threshold: Mapped[float] = mapped_column(Float, default=0.35, nullable=False)
    calibration_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    vehicles_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    violations_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    avg_speed_kmh: Mapped[float | None] = mapped_column(Float, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    zone: Mapped[MonitoringZone | None] = relationship("MonitoringZone", back_populates="videos")
    detections: Mapped[list[VehicleDetection]] = relationship(
        "VehicleDetection", back_populates="video", cascade="all, delete-orphan"
    )
    measurements: Mapped[list[SpeedMeasurement]] = relationship(
        "SpeedMeasurement", back_populates="video", cascade="all, delete-orphan"
    )
    violations: Mapped[list[SpeedViolation]] = relationship(
        "SpeedViolation", back_populates="video", cascade="all, delete-orphan"
    )


class VehicleDetection(Base):
    __tablename__ = "vehicle_detections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    video_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("uploaded_videos.id", ondelete="CASCADE"), nullable=False, index=True
    )
    zone_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("monitoring_zones.id", ondelete="SET NULL"), nullable=True, index=True
    )
    tracking_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    vehicle_class: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    frame_number: Mapped[int] = mapped_column(Integer, nullable=False)
    timestamp_sec: Mapped[float] = mapped_column(Float, nullable=False)
    bbox_x1: Mapped[float] = mapped_column(Float, nullable=False)
    bbox_y1: Mapped[float] = mapped_column(Float, nullable=False)
    bbox_x2: Mapped[float] = mapped_column(Float, nullable=False)
    bbox_y2: Mapped[float] = mapped_column(Float, nullable=False)
    centroid_x: Mapped[float] = mapped_column(Float, nullable=False)
    centroid_y: Mapped[float] = mapped_column(Float, nullable=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    video: Mapped[UploadedVideo] = relationship("UploadedVideo", back_populates="detections")


class SpeedMeasurement(Base):
    __tablename__ = "speed_measurements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    video_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("uploaded_videos.id", ondelete="CASCADE"), nullable=False, index=True
    )
    zone_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("monitoring_zones.id", ondelete="SET NULL"), nullable=True, index=True
    )
    tracking_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    vehicle_class: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    estimated_speed_kmh: Mapped[float] = mapped_column(Float, nullable=False)
    distance_meters: Mapped[float] = mapped_column(Float, nullable=False)
    duration_seconds: Mapped[float] = mapped_column(Float, nullable=False)
    sample_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    calibration_method: Mapped[str] = mapped_column(String(40), nullable=False)
    calibration_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    is_reliable: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    reliability_note: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    timestamp_sec: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    video: Mapped[UploadedVideo] = relationship("UploadedVideo", back_populates="measurements")


class SpeedViolation(Base):
    __tablename__ = "speed_violations"
    __table_args__ = (
        UniqueConstraint("video_id", "tracking_id", name="uq_violation_video_track"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    video_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("uploaded_videos.id", ondelete="CASCADE"), nullable=False, index=True
    )
    zone_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("monitoring_zones.id", ondelete="SET NULL"), nullable=True, index=True
    )
    tracking_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    vehicle_class: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    estimated_speed_kmh: Mapped[float] = mapped_column(Float, nullable=False)
    speed_limit_kmh: Mapped[float] = mapped_column(Float, nullable=False)
    excess_speed_kmh: Mapped[float] = mapped_column(Float, nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    calibration_method: Mapped[str] = mapped_column(String(40), default="linear_ppm", nullable=False)
    calibration_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_reliable: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    evidence_frame_filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    detection_timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False, index=True
    )
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    video: Mapped[UploadedVideo] = relationship("UploadedVideo", back_populates="violations")
    zone: Mapped[MonitoringZone | None] = relationship("MonitoringZone", back_populates="violations")


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    alert_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    severity: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    zone_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("monitoring_zones.id", ondelete="SET NULL"), nullable=True, index=True
    )
    video_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("uploaded_videos.id", ondelete="SET NULL"), nullable=True
    )
    tracking_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    is_acknowledged: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False, index=True
    )

    zone: Mapped[MonitoringZone | None] = relationship("MonitoringZone", back_populates="alerts")


class SystemSetting(Base):
    __tablename__ = "system_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    key: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    value_type: Mapped[str] = mapped_column(String(20), default="string", nullable=False)
    description: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )
