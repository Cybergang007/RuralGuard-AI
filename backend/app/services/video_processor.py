from __future__ import annotations

import json
import logging
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from sqlalchemy.orm import Session

from app.ai.detector import CLASS_COLORS_BGR, VehicleDetector
from app.core.config import settings
from app.database.session import SessionLocal
from app.models.entities import (
    Alert,
    MonitoringZone,
    SpeedMeasurement,
    UploadedVideo,
    VehicleDetection,
)
from app.services.risk_engine import recalculate_zone_risk
from app.services.settings_service import get_all_settings
from app.services.speed_estimator import (
    CalibratedSpeedEstimator,
    SpeedTrackerBuffer,
    TrackPoint,
)
from app.services.violation_engine import classify_severity, record_violation_if_needed

logger = logging.getLogger(__name__)


def inspect_video_metadata(video_path: Path) -> dict[str, Any]:
    """Extract duration, fps, resolution, and frame count using OpenCV."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise ValueError("Unable to open video file with OpenCV.")
    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
        if fps <= 0 or np.isnan(fps):
            fps = 25.0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        duration = round(total_frames / fps, 2) if total_frames > 0 and fps > 0 else 0.0
        return {
            "fps": round(fps, 3),
            "total_frames": total_frames,
            "width": width,
            "height": height,
            "duration_seconds": duration,
        }
    finally:
        cap.release()


def _create_video_writer(output_path: Path, fps: float, width: int, height: int) -> tuple[cv2.VideoWriter, Path]:
    """Create a browser-friendly MP4 VideoWriter with graceful codec fallback."""
    candidates = [
        ("avc1", output_path),
        ("H264", output_path),
        ("mp4v", output_path),
    ]
    for codec, path in candidates:
        fourcc = cv2.VideoWriter_fourcc(*codec)
        writer = cv2.VideoWriter(str(path), fourcc, max(1.0, fps), (width, height))
        if writer.isOpened():
            logger.info("Opened video writer with codec '%s' -> %s", codec, path.name)
            return writer, path
        writer.release()

    # Fallback AVI container if MP4 codecs are missing in environment
    avi_path = output_path.with_suffix(".avi")
    writer = cv2.VideoWriter(str(avi_path), cv2.VideoWriter_fourcc(*"MJPG"), max(1.0, fps), (width, height))
    if writer.isOpened():
        logger.warning("MP4 codecs unavailable; falling back to MJPG AVI -> %s", avi_path.name)
        return writer, avi_path

    raise RuntimeError("No working OpenCV video encoder found in this environment.")


def _try_transcode_h264(input_path: Path) -> Path:
    """Optional ffmpeg transcode to H.264/AAC-free faststart MP4 if ffmpeg exists on PATH."""
    target = input_path.with_name(f"{input_path.stem}_web.mp4")
    try:
        proc = subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(input_path),
                "-vcodec",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-an",
                str(target),
            ],
            capture_output=True,
            timeout=120,
            check=False,
        )
        if proc.returncode == 0 and target.exists() and target.stat().st_size > 0:
            input_path.unlink(missing_ok=True)
            return target
    except FileNotFoundError:
        pass
    except Exception as exc:
        logger.debug("ffmpeg transcode skipped: %s", exc)
    target.unlink(missing_ok=True)
    return input_path


def _draw_calibration_overlay(frame: np.ndarray, estimator: CalibratedSpeedEstimator) -> None:
    """Render reference line or 4-point homography zone overlay onto frame."""
    cal = estimator.raw_calibration
    if estimator.method == "homography" and cal.get("src_points") and len(cal["src_points"]) == 4:
        pts = np.array([[int(p["x"]), int(p["y"])] for p in cal["src_points"]], dtype=np.int32)
        overlay = frame.copy()
        cv2.polylines(overlay, [pts], isClosed=True, color=(212, 182, 6), thickness=2)
        cv2.fillPoly(overlay, [pts], color=(120, 90, 15))
        cv2.addWeighted(overlay, 0.14, frame, 0.86, 0, frame)
        for idx, pt in enumerate(pts):
            cv2.circle(frame, tuple(pt), 5, (212, 182, 6), -1)
            cv2.putText(
                frame,
                f"P{idx + 1}",
                (int(pt[0]) + 7, int(pt[1]) - 6),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (212, 182, 6),
                1,
                cv2.LINE_AA,
            )
    elif cal.get("ref_point_1") and cal.get("ref_point_2"):
        p1 = (int(cal["ref_point_1"]["x"]), int(cal["ref_point_1"]["y"]))
        p2 = (int(cal["ref_point_2"]["x"]), int(cal["ref_point_2"]["y"]))
        cv2.line(frame, p1, p2, (212, 182, 6), 2, cv2.LINE_AA)
        cv2.circle(frame, p1, 5, (212, 182, 6), -1)
        cv2.circle(frame, p2, 5, (212, 182, 6), -1)
        mid = ((p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2 - 8)
        label = f"REF {cal.get('ref_distance_meters', '?')}m"
        cv2.putText(frame, label, mid, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (212, 182, 6), 1, cv2.LINE_AA)


def _draw_hud(
    frame: np.ndarray,
    *,
    zone_name: str,
    speed_limit_kmh: float,
    active_count: int,
    unique_count: int,
    violations_count: int,
    method: str,
) -> None:
    """Draw clean command-center HUD strip at top of annotated video."""
    h, w = frame.shape[:2]
    bar_h = max(36, int(h * 0.065))
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, bar_h), (24, 15, 9), -1)
    cv2.addWeighted(overlay, 0.78, frame, 0.22, 0, frame)
    cv2.line(frame, (0, bar_h), (w, bar_h), (212, 182, 6), 1)

    text = (
        f"RURALGUARD AI | {zone_name} | Limit: {speed_limit_kmh:.0f} km/h | "
        f"Active: {active_count} | Tracked: {unique_count} | Alerts: {violations_count} | "
        f"Cal: {method} (EST)"
    )
    scale = 0.5 if w >= 900 else 0.4
    cv2.putText(
        frame,
        text,
        (12, int(bar_h * 0.66)),
        cv2.FONT_HERSHEY_SIMPLEX,
        scale,
        (240, 244, 248),
        1,
        cv2.LINE_AA,
    )


def _record_processing_failure(db: Session, video: UploadedVideo, message: str, mode: str) -> None:
    video.status = "failed"
    video.detection_mode = mode
    video.error_message = message
    db.add(
        Alert(
            alert_type="processing_failure",
            severity="critical",
            title="Video Processing Failed",
            message=f"Video '{video.original_filename}' could not be processed: {message}",
            zone_id=video.zone_id,
            video_id=video.id,
            is_read=False,
            is_acknowledged=False,
            is_demo=False,
        )
    )
    db.commit()


def process_video_job(video_id: int, target_fps: int | None = None) -> None:
    """
    Background worker that performs REAL OpenCV + Ultralytics YOLO + ByteTrack
    vehicle detection, tracking, calibrated speed estimation, violation detection,
    annotated video rendering, and evidence snapshot saving.

    Never silently substitutes mock detections when YOLO is unavailable.
    """
    db = SessionLocal()
    try:
        video = db.query(UploadedVideo).filter(UploadedVideo.id == video_id).first()
        if not video:
            logger.error("Video id=%s not found for processing.", video_id)
            return

        app_settings = get_all_settings(db)
        warning_excess = float(app_settings.get("warning_excess_kmh", settings.warning_excess_kmh))
        critical_excess = float(app_settings.get("critical_excess_kmh", settings.critical_excess_kmh))
        configured_fps = int(target_fps or app_settings.get("processing_fps", settings.default_processing_fps))
        model_name = str(app_settings.get("yolo_model_name", settings.yolo_model_name))
        default_ppm = float(app_settings.get("default_pixels_per_meter", settings.default_pixels_per_meter))

        zone = (
            db.query(MonitoringZone).filter(MonitoringZone.id == video.zone_id).first()
            if video.zone_id
            else None
        )
        zone_name = zone.name if zone else "General Rural Road"
        speed_limit = float(video.speed_limit_kmh or (zone.speed_limit_kmh if zone else settings.default_speed_limit_kmh))

        # Resolve calibration (video override > zone calibration > explicit default ppm)
        calibration: dict[str, Any]
        if video.calibration_json:
            calibration = json.loads(video.calibration_json)
        elif zone and zone.calibration_json:
            calibration = json.loads(zone.calibration_json)
        else:
            calibration = {
                "method": "linear_ppm",
                "pixels_per_meter": default_ppm,
                "note": "Default linear px/m calibration applied. Configure reference distance or homography for higher accuracy.",
            }

        input_path = settings.upload_path / video.stored_filename
        if not input_path.exists():
            _record_processing_failure(db, video, f"Source video file not found: {video.stored_filename}", "missing_file")
            return

        video.status = "processing"
        video.progress_pct = 2.0
        video.error_message = None
        video.model_name = model_name
        video.detection_mode = "yolo_bytetrack"
        video.calibration_json = json.dumps(calibration)
        # Clear prior results on reprocess
        db.query(VehicleDetection).filter(VehicleDetection.video_id == video.id).delete()
        db.query(SpeedMeasurement).filter(SpeedMeasurement.video_id == video.id).delete()
        from app.models.entities import SpeedViolation
        db.query(SpeedViolation).filter(SpeedViolation.video_id == video.id).delete()
        db.commit()

        detector = VehicleDetector(
            model_name=model_name,
            confidence_threshold=float(video.confidence_threshold or app_settings.get("detection_confidence", 0.35)),
            tracker=settings.yolo_tracker,
        )
        if not detector.load():
            _record_processing_failure(
                db,
                video,
                detector.load_error or "YOLO model failed to initialize.",
                "yolo_unavailable",
            )
            return

        cap = cv2.VideoCapture(str(input_path))
        if not cap.isOpened():
            _record_processing_failure(db, video, "OpenCV failed to decode the uploaded video.", "decode_error")
            return

        raw_fps = float(cap.get(cv2.CAP_PROP_FPS) or 25.0)
        if raw_fps <= 0 or np.isnan(raw_fps):
            raw_fps = 25.0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 640)
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 480)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        frame_stride = max(1, int(round(raw_fps / max(1, configured_fps))))
        output_fps = max(1.0, raw_fps / frame_stride)

        settings.ensure_directories()
        out_name = f"processed_{video.id}_{uuid.uuid4().hex[:8]}.mp4"
        out_path = settings.processed_path / out_name
        writer, actual_out_path = _create_video_writer(out_path, output_fps, width, height)

        estimator = CalibratedSpeedEstimator(calibration)
        tracker_buffer = SpeedTrackerBuffer(max_points_per_track=180)
        latest_estimates: dict[int, Any] = {}
        unique_tracks: set[int] = set()
        evidence_saved: set[int] = set()
        violations_created = 0
        pending_detections: list[VehicleDetection] = []

        frame_idx = 0
        processed_count = 0

        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                frame_idx += 1
                if (frame_idx - 1) % frame_stride != 0:
                    continue

                processed_count += 1
                timestamp_sec = (frame_idx - 1) / raw_fps
                detections = detector.detect_and_track(frame)

                _draw_calibration_overlay(frame, estimator)

                for det in detections:
                    unique_tracks.add(det.tracking_id)
                    tracker_buffer.record(
                        det.tracking_id,
                        TrackPoint(
                            frame_number=frame_idx,
                            timestamp_sec=timestamp_sec,
                            x=det.centroid[0],
                            y=det.centroid[1],
                            vehicle_class=det.vehicle_class,
                        ),
                    )

                    # Store periodic detection rows (every 3rd processed frame per track or first appearance)
                    if processed_count % 3 == 1 or len(tracker_buffer.get(det.tracking_id)) == 1:
                        pending_detections.append(
                            VehicleDetection(
                                video_id=video.id,
                                zone_id=video.zone_id,
                                tracking_id=det.tracking_id,
                                vehicle_class=det.vehicle_class,
                                confidence=round(det.confidence, 3),
                                frame_number=frame_idx,
                                timestamp_sec=round(timestamp_sec, 3),
                                bbox_x1=round(det.bbox[0], 1),
                                bbox_y1=round(det.bbox[1], 1),
                                bbox_x2=round(det.bbox[2], 1),
                                bbox_y2=round(det.bbox[3], 1),
                                centroid_x=round(det.centroid[0], 1),
                                centroid_y=round(det.centroid[1], 1),
                                is_demo=False,
                            )
                        )

                    pts = tracker_buffer.get(det.tracking_id)
                    est = estimator.estimate_track_speed(det.tracking_id, pts, raw_fps)
                    if est is not None:
                        latest_estimates[det.tracking_id] = est

                    # Draw bounding box & label
                    x1, y1, x2, y2 = [int(v) for v in det.bbox]
                    color = CLASS_COLORS_BGR.get(det.vehicle_class, (255, 255, 255))
                    speed_label = ""
                    if est is not None and est.estimated_speed_kmh > 0:
                        sev, _ = classify_severity(
                            est.estimated_speed_kmh, speed_limit, warning_excess, critical_excess
                        )
                        if sev == "critical":
                            color = (68, 68, 239)   # Red BGR
                        elif sev == "warning":
                            color = (11, 158, 245)  # Amber BGR
                        rel_suffix = "" if est.is_reliable else " (?)"
                        speed_label = f" | ~{est.estimated_speed_kmh:.0f} km/h{rel_suffix}"

                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                    label = f"#{det.tracking_id} {det.vehicle_class}{speed_label}"
                    (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                    label_y1 = max(0, y1 - th - 10)
                    cv2.rectangle(frame, (x1, label_y1), (x1 + tw + 8, label_y1 + th + 8), color, -1)
                    cv2.putText(
                        frame,
                        label,
                        (x1 + 4, label_y1 + th + 3),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        (12, 16, 24),
                        1,
                        cv2.LINE_AA,
                    )

                    # Save evidence frame snapshot for reliable violations (once per track)
                    if (
                        est is not None
                        and est.is_reliable
                        and est.estimated_speed_kmh > speed_limit
                        and det.tracking_id not in evidence_saved
                    ):
                        evidence_filename = f"evidence_v{video.id}_t{det.tracking_id}_{uuid.uuid4().hex[:6]}.jpg"
                        evidence_path = settings.evidence_path / evidence_filename
                        cv2.imwrite(str(evidence_path), frame)
                        evidence_saved.add(det.tracking_id)

                        violation = record_violation_if_needed(
                            db,
                            video_id=video.id,
                            zone_id=video.zone_id,
                            tracking_id=det.tracking_id,
                            vehicle_class=det.vehicle_class,
                            estimated_speed_kmh=est.estimated_speed_kmh,
                            speed_limit_kmh=speed_limit,
                            warning_excess_kmh=warning_excess,
                            critical_excess_kmh=critical_excess,
                            calibration_method=est.calibration_method,
                            calibration_dict=est.calibration_snapshot,
                            is_reliable=est.is_reliable,
                            evidence_frame_filename=evidence_filename,
                            detection_timestamp=datetime.now(timezone.utc),
                            is_demo=False,
                        )
                        if violation is not None:
                            violations_created += 1

                    # Draw short motion trail
                    if len(pts) > 1:
                        trail = np.array([[int(p.x), int(p.y)] for p in pts[-12:]], dtype=np.int32)
                        cv2.polylines(frame, [trail], False, color, 2, cv2.LINE_AA)

                _draw_hud(
                    frame,
                    zone_name=zone_name,
                    speed_limit_kmh=speed_limit,
                    active_count=len(detections),
                    unique_count=len(unique_tracks),
                    violations_count=violations_created,
                    method=estimator.method,
                )
                writer.write(frame)

                if len(pending_detections) >= 150:
                    db.bulk_save_objects(pending_detections)
                    pending_detections.clear()

                if processed_count % 10 == 0:
                    progress = (
                        min(94.0, (frame_idx / total_frames) * 90.0 + 4.0)
                        if total_frames > 0
                        else min(90.0, processed_count * 0.5)
                    )
                    video.progress_pct = round(progress, 1)
                    video.processed_frames = processed_count
                    video.vehicles_count = len(unique_tracks)
                    video.violations_count = violations_created
                    db.commit()
        finally:
            cap.release()
            writer.release()

        if pending_detections:
            db.bulk_save_objects(pending_detections)
            pending_detections.clear()

        # Transcode to H.264 if ffmpeg is available for maximum browser compatibility
        final_out_path = _try_transcode_h264(actual_out_path)

        # Persist final per-track SpeedMeasurement records
        reliable_speeds: list[float] = []
        for track_id, est in latest_estimates.items():
            db.add(
                SpeedMeasurement(
                    video_id=video.id,
                    zone_id=video.zone_id,
                    tracking_id=track_id,
                    vehicle_class=est.vehicle_class,
                    estimated_speed_kmh=est.estimated_speed_kmh,
                    distance_meters=est.distance_meters,
                    duration_seconds=est.duration_seconds,
                    sample_count=est.sample_count,
                    calibration_method=est.calibration_method,
                    calibration_json=json.dumps(est.calibration_snapshot),
                    confidence_score=est.confidence_score,
                    is_reliable=est.is_reliable,
                    reliability_note=est.reliability_note,
                    timestamp_sec=est.timestamp_sec,
                    is_demo=False,
                )
            )
            if est.is_reliable:
                reliable_speeds.append(est.estimated_speed_kmh)

        # Check if any newly completed reliable track crossed limit without evidence frame
        for track_id, est in latest_estimates.items():
            if est.is_reliable and est.estimated_speed_kmh > speed_limit and track_id not in evidence_saved:
                v = record_violation_if_needed(
                    db,
                    video_id=video.id,
                    zone_id=video.zone_id,
                    tracking_id=track_id,
                    vehicle_class=est.vehicle_class,
                    estimated_speed_kmh=est.estimated_speed_kmh,
                    speed_limit_kmh=speed_limit,
                    warning_excess_kmh=warning_excess,
                    critical_excess_kmh=critical_excess,
                    calibration_method=est.calibration_method,
                    calibration_dict=est.calibration_snapshot,
                    is_reliable=est.is_reliable,
                    evidence_frame_filename=None,
                    detection_timestamp=datetime.now(timezone.utc),
                    is_demo=False,
                )
                if v is not None:
                    violations_created += 1

        video.processed_filename = final_out_path.name
        video.processed_frames = processed_count
        video.total_frames = total_frames or frame_idx
        video.vehicles_count = len(unique_tracks)
        video.violations_count = violations_created
        video.avg_speed_kmh = round(float(np.mean(reliable_speeds)), 2) if reliable_speeds else None
        video.status = "completed"
        video.progress_pct = 100.0
        video.completed_at = datetime.now(timezone.utc)

        if zone is not None:
            recalculate_zone_risk(db, zone)

        db.commit()
        logger.info(
            "Video id=%s completed: %d vehicles tracked, %d violations, output=%s",
            video.id,
            len(unique_tracks),
            violations_created,
            final_out_path.name,
        )
    except Exception as exc:
        logger.exception("Unexpected error processing video id=%s", video_id)
        try:
            video = db.query(UploadedVideo).filter(UploadedVideo.id == video_id).first()
            if video:
                _record_processing_failure(db, video, str(exc), "processing_error")
        except Exception:
            db.rollback()
    finally:
        db.close()
