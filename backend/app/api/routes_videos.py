from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import get_db
from app.models.entities import (
    MonitoringZone,
    SpeedMeasurement,
    SpeedViolation,
    UploadedVideo,
)
from app.schemas.schemas import VideoOut, VideoProcessRequest, VideoStatusOut
from app.services.settings_service import get_setting_value
from app.services.video_processor import inspect_video_metadata, process_video_job
from app.utils.file_utils import (
    generate_stored_filename,
    safe_resolve_child,
    sanitize_filename,
    validate_video_extension,
)

router = APIRouter(prefix="/videos", tags=["Videos"])


def _serialize_video(video: UploadedVideo, zone_name: str | None = None) -> VideoOut:
    cal = json.loads(video.calibration_json) if video.calibration_json else None
    raw_url = None if video.is_demo else f"/api/videos/{video.id}/stream/raw"
    processed_url = (
        f"/api/videos/{video.id}/stream/processed"
        if video.processed_filename and not video.is_demo
        else None
    )
    return VideoOut(
        id=video.id,
        original_filename=video.original_filename,
        stored_filename=video.stored_filename,
        processed_filename=video.processed_filename,
        zone_id=video.zone_id,
        zone_name=zone_name,
        file_size_bytes=video.file_size_bytes,
        duration_seconds=video.duration_seconds,
        fps=video.fps,
        width=video.width,
        height=video.height,
        total_frames=video.total_frames,
        processed_frames=video.processed_frames,
        status=video.status,
        progress_pct=video.progress_pct,
        detection_mode=video.detection_mode,
        model_name=video.model_name,
        speed_limit_kmh=video.speed_limit_kmh,
        confidence_threshold=video.confidence_threshold,
        calibration=cal,
        vehicles_count=video.vehicles_count,
        violations_count=video.violations_count,
        avg_speed_kmh=video.avg_speed_kmh,
        error_message=video.error_message,
        is_demo=video.is_demo,
        created_at=video.created_at,
        completed_at=video.completed_at,
        raw_video_url=raw_url,
        processed_video_url=processed_url,
    )


@router.post("/upload", response_model=VideoOut, status_code=status.HTTP_201_CREATED)
async def upload_video(
    file: UploadFile = File(...),
    zone_id: int | None = Form(default=None),
    speed_limit_kmh: float | None = Form(default=None),
    confidence_threshold: float | None = Form(default=None),
    calibration_json: str | None = Form(default=None),
    db: Session = Depends(get_db),
):
    """Upload a road video (MP4/AVI/MOV), validate extension & size, and persist metadata."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing uploaded filename.")

    validate_video_extension(file.filename, settings.allowed_extensions_set)
    settings.ensure_directories()

    zone: MonitoringZone | None = None
    if zone_id is not None:
        zone = db.query(MonitoringZone).filter(MonitoringZone.id == zone_id).first()
        if not zone:
            raise HTTPException(status_code=404, detail=f"Monitoring zone {zone_id} not found.")

    stored_name = generate_stored_filename(file.filename)
    destination = safe_resolve_child(settings.upload_path, stored_name)

    bytes_written = 0
    chunk_size = 1024 * 1024  # 1 MB
    try:
        with destination.open("wb") as out_file:
            while True:
                chunk = await file.read(chunk_size)
                if not chunk:
                    break
                bytes_written += len(chunk)
                if bytes_written > settings.max_upload_bytes:
                    out_file.close()
                    destination.unlink(missing_ok=True)
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=f"File exceeds maximum allowed size of {settings.max_upload_size_mb} MB.",
                    )
                out_file.write(chunk)
    except HTTPException:
        raise
    except Exception as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"Failed to store uploaded file: {exc}")

    if bytes_written == 0:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    try:
        meta = inspect_video_metadata(destination)
    except Exception as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(
            status_code=400,
            detail=f"Uploaded file is not a valid readable video: {exc}",
        )

    parsed_cal = None
    if calibration_json:
        try:
            parsed_cal = json.loads(calibration_json)
        except json.JSONDecodeError as exc:
            destination.unlink(missing_ok=True)
            raise HTTPException(status_code=400, detail=f"Invalid calibration_json: {exc}")
    elif zone and zone.calibration_json:
        parsed_cal = json.loads(zone.calibration_json)

    default_limit = float(get_setting_value(db, "default_speed_limit_kmh", settings.default_speed_limit_kmh))
    default_conf = float(get_setting_value(db, "detection_confidence", settings.default_confidence))
    resolved_limit = float(speed_limit_kmh or (zone.speed_limit_kmh if zone else default_limit))
    resolved_conf = float(confidence_threshold or default_conf)

    video = UploadedVideo(
        original_filename=sanitize_filename(file.filename),
        stored_filename=stored_name,
        zone_id=zone.id if zone else None,
        file_size_bytes=bytes_written,
        duration_seconds=meta["duration_seconds"],
        fps=meta["fps"],
        width=meta["width"],
        height=meta["height"],
        total_frames=meta["total_frames"],
        processed_frames=0,
        status="uploaded",
        progress_pct=0.0,
        detection_mode="yolo_pending",
        speed_limit_kmh=resolved_limit,
        confidence_threshold=resolved_conf,
        calibration_json=json.dumps(parsed_cal) if parsed_cal else None,
        is_demo=False,
    )
    db.add(video)
    db.commit()
    db.refresh(video)
    return _serialize_video(video, zone.name if zone else None)


@router.get("", response_model=list[VideoOut])
def list_videos(
    include_demo: bool = True,
    db: Session = Depends(get_db),
):
    query = db.query(UploadedVideo)
    if not include_demo:
        query = query.filter(UploadedVideo.is_demo.is_(False))
    videos = query.order_by(UploadedVideo.created_at.desc()).all()
    zone_map = {z.id: z.name for z in db.query(MonitoringZone).all()}
    return [_serialize_video(v, zone_map.get(v.zone_id)) for v in videos]


@router.get("/{video_id}", response_model=dict[str, Any])
def get_video_detail(video_id: int, db: Session = Depends(get_db)):
    video = db.query(UploadedVideo).filter(UploadedVideo.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found.")

    zone_name = None
    if video.zone_id:
        zone = db.query(MonitoringZone).filter(MonitoringZone.id == video.zone_id).first()
        zone_name = zone.name if zone else None

    measurements = (
        db.query(SpeedMeasurement)
        .filter(SpeedMeasurement.video_id == video.id)
        .order_by(SpeedMeasurement.tracking_id.asc())
        .all()
    )
    violations = (
        db.query(SpeedViolation)
        .filter(SpeedViolation.video_id == video.id)
        .order_by(SpeedViolation.estimated_speed_kmh.desc())
        .all()
    )

    class_counts: dict[str, int] = {}
    for m in measurements:
        class_counts[m.vehicle_class] = class_counts.get(m.vehicle_class, 0) + 1

    return {
        "video": _serialize_video(video, zone_name).model_dump(mode="json"),
        "class_breakdown": [
            {"vehicle_class": k, "count": v} for k, v in sorted(class_counts.items())
        ],
        "measurements": [
            {
                "id": m.id,
                "tracking_id": m.tracking_id,
                "vehicle_class": m.vehicle_class,
                "estimated_speed_kmh": m.estimated_speed_kmh,
                "distance_meters": m.distance_meters,
                "duration_seconds": m.duration_seconds,
                "sample_count": m.sample_count,
                "calibration_method": m.calibration_method,
                "confidence_score": m.confidence_score,
                "is_reliable": m.is_reliable,
                "reliability_note": m.reliability_note,
            }
            for m in measurements
        ],
        "violations": [
            {
                "id": v.id,
                "tracking_id": v.tracking_id,
                "vehicle_class": v.vehicle_class,
                "estimated_speed_kmh": v.estimated_speed_kmh,
                "speed_limit_kmh": v.speed_limit_kmh,
                "excess_speed_kmh": v.excess_speed_kmh,
                "severity": v.severity,
                "is_reliable": v.is_reliable,
                "evidence_frame_url": (
                    f"/api/violations/{v.id}/evidence" if v.evidence_frame_filename else None
                ),
            }
            for v in violations
        ],
    }


@router.post("/{video_id}/process", response_model=VideoStatusOut)
def trigger_video_processing(
    video_id: int,
    background_tasks: BackgroundTasks,
    payload: VideoProcessRequest | None = None,
    db: Session = Depends(get_db),
):
    video = db.query(UploadedVideo).filter(UploadedVideo.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found.")
    if video.is_demo:
        raise HTTPException(
            status_code=400,
            detail="Seeded demonstration records have no raw video file. Upload a video to run YOLO processing.",
        )
    if video.status == "processing":
        raise HTTPException(status_code=409, detail="Video is already being processed.")

    if payload:
        if payload.zone_id is not None:
            zone = db.query(MonitoringZone).filter(MonitoringZone.id == payload.zone_id).first()
            if not zone:
                raise HTTPException(status_code=404, detail="Monitoring zone not found.")
            video.zone_id = zone.id
            if payload.speed_limit_kmh is None:
                video.speed_limit_kmh = zone.speed_limit_kmh
        if payload.speed_limit_kmh is not None:
            video.speed_limit_kmh = payload.speed_limit_kmh
        if payload.confidence_threshold is not None:
            video.confidence_threshold = payload.confidence_threshold
        if payload.calibration is not None:
            video.calibration_json = json.dumps(payload.calibration.model_dump(mode="json"))

    video.status = "queued"
    video.progress_pct = 0.0
    video.error_message = None
    db.commit()

    background_tasks.add_task(
        process_video_job,
        video.id,
        payload.target_fps if payload else None,
    )

    return VideoStatusOut(
        id=video.id,
        status=video.status,
        progress_pct=video.progress_pct,
        processed_frames=video.processed_frames,
        total_frames=video.total_frames,
        detection_mode=video.detection_mode,
        model_name=video.model_name,
        vehicles_count=video.vehicles_count,
        violations_count=video.violations_count,
        avg_speed_kmh=video.avg_speed_kmh,
        error_message=video.error_message,
        processed_video_url=None,
    )


@router.get("/{video_id}/status", response_model=VideoStatusOut)
def get_video_status(video_id: int, db: Session = Depends(get_db)):
    video = db.query(UploadedVideo).filter(UploadedVideo.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found.")
    return VideoStatusOut(
        id=video.id,
        status=video.status,
        progress_pct=video.progress_pct,
        processed_frames=video.processed_frames,
        total_frames=video.total_frames,
        detection_mode=video.detection_mode,
        model_name=video.model_name,
        vehicles_count=video.vehicles_count,
        violations_count=video.violations_count,
        avg_speed_kmh=video.avg_speed_kmh,
        error_message=video.error_message,
        processed_video_url=(
            f"/api/videos/{video.id}/stream/processed"
            if video.processed_filename and not video.is_demo
            else None
        ),
    )


@router.get("/{video_id}/stream/raw")
def stream_raw_video(video_id: int, db: Session = Depends(get_db)):
    video = db.query(UploadedVideo).filter(UploadedVideo.id == video_id).first()
    if not video or video.is_demo:
        raise HTTPException(status_code=404, detail="Raw video file not available.")
    path = safe_resolve_child(settings.upload_path, video.stored_filename)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Stored video file not found on server.")
    media = "video/mp4" if path.suffix.lower() == ".mp4" else "application/octet-stream"
    return FileResponse(path, media_type=media, filename=video.original_filename)


@router.get("/{video_id}/stream/processed")
def stream_processed_video(video_id: int, db: Session = Depends(get_db)):
    video = db.query(UploadedVideo).filter(UploadedVideo.id == video_id).first()
    if not video or not video.processed_filename:
        raise HTTPException(status_code=404, detail="Processed video not available.")
    path = safe_resolve_child(settings.processed_path, video.processed_filename)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Processed video file not found on server.")
    media = "video/mp4" if path.suffix.lower() == ".mp4" else "video/x-msvideo"
    return FileResponse(path, media_type=media, filename=f"annotated_{video.original_filename}")


@router.get("/{video_id}/frame-preview")
def get_video_first_frame(video_id: int, db: Session = Depends(get_db)):
    """Extract the first frame of an uploaded video as JPEG for interactive calibration UI."""
    import cv2
    from fastapi.responses import Response

    video = db.query(UploadedVideo).filter(UploadedVideo.id == video_id).first()
    if not video or video.is_demo:
        raise HTTPException(status_code=404, detail="Video frame preview not available for demo record.")
    path = safe_resolve_child(settings.upload_path, video.stored_filename)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Video file not found.")

    cap = cv2.VideoCapture(str(path))
    try:
        ret, frame = cap.read()
        if not ret:
            raise HTTPException(status_code=500, detail="Could not read frame from video.")
        ok, buf = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
        if not ok:
            raise HTTPException(status_code=500, detail="Failed to encode preview frame.")
        return Response(content=buf.tobytes(), media_type="image/jpeg")
    finally:
        cap.release()


@router.delete("/{video_id}", status_code=status.HTTP_200_OK)
def delete_video(video_id: int, db: Session = Depends(get_db)):
    video = db.query(UploadedVideo).filter(UploadedVideo.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found.")
    if not video.is_demo:
        try:
            raw_path = safe_resolve_child(settings.upload_path, video.stored_filename)
            raw_path.unlink(missing_ok=True)
        except Exception:
            pass
        if video.processed_filename:
            try:
                proc_path = safe_resolve_child(settings.processed_path, video.processed_filename)
                proc_path.unlink(missing_ok=True)
            except Exception:
                pass
    db.delete(video)
    db.commit()
    return {"deleted": True, "id": video_id}
