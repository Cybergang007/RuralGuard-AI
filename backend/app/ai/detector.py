from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from app.core.config import settings

logger = logging.getLogger(__name__)

# COCO dataset vehicle class IDs
VEHICLE_CLASS_MAP: dict[int, str] = {
    2: "car",
    3: "motorcycle",
    5: "bus",
    7: "truck",
}

CLASS_COLORS_BGR: dict[str, tuple[int, int, int]] = {
    "car": (235, 190, 50),        # Cyan-blue
    "motorcycle": (80, 220, 120), # Green-mint
    "bus": (60, 175, 255),        # Amber-orange
    "truck": (200, 110, 255),     # Violet-pink
}


@dataclass
class DetectedVehicle:
    tracking_id: int
    vehicle_class: str
    confidence: float
    bbox: tuple[float, float, float, float]  # x1, y1, x2, y2
    centroid: tuple[float, float]


@dataclass
class ModelAvailability:
    available: bool
    model_name: str
    model_path: str | None
    device: str
    ultralytics_installed: bool
    weights_present: bool
    tracker: str
    message: str


def check_model_availability(model_name: str | None = None) -> ModelAvailability:
    """Inspect whether Ultralytics YOLO and weights are ready without triggering downloads."""
    target_name = model_name or settings.yolo_model_name
    local_weights = settings.models_path / target_name
    fallback_weights = Path(target_name)

    ultralytics_installed = False
    device = "cpu"
    try:
        import torch  # noqa: F401
        device = "cuda" if torch.cuda.is_available() else "cpu"
    except Exception:
        device = "cpu"

    try:
        import ultralytics  # noqa: F401
        ultralytics_installed = True
    except Exception as exc:
        return ModelAvailability(
            available=False,
            model_name=target_name,
            model_path=None,
            device=device,
            ultralytics_installed=False,
            weights_present=local_weights.exists(),
            tracker=settings.yolo_tracker,
            message=(
                f"Ultralytics package is not available ({exc}). "
                "Install with: pip install ultralytics lap"
            ),
        )

    weights_path: Path | None = None
    if local_weights.exists():
        weights_path = local_weights
    elif fallback_weights.exists():
        weights_path = fallback_weights

    if weights_path is not None:
        return ModelAvailability(
            available=True,
            model_name=target_name,
            model_path=str(weights_path),
            device=device,
            ultralytics_installed=True,
            weights_present=True,
            tracker=settings.yolo_tracker,
            message=f"YOLO model ready at {weights_path.name} ({device}).",
        )

    return ModelAvailability(
        available=True,
        model_name=target_name,
        model_path=None,
        device=device,
        ultralytics_installed=True,
        weights_present=False,
        tracker=settings.yolo_tracker,
        message=(
            f"Ultralytics is installed. Model weights '{target_name}' are not yet cached in "
            f"{settings.models_path}. They will be downloaded automatically on first processing "
            "run if internet access is available."
        ),
    )


class VehicleDetector:
    """Wrapper around Ultralytics YOLO + ByteTrack for multi-frame vehicle tracking."""

    def __init__(
        self,
        model_name: str | None = None,
        confidence_threshold: float = 0.35,
        tracker: str | None = None,
    ) -> None:
        self.model_name = model_name or settings.yolo_model_name
        self.confidence_threshold = float(confidence_threshold)
        self.tracker = tracker or settings.yolo_tracker
        self.model: Any = None
        self.model_path: str | None = None
        self.is_loaded = False
        self.load_error: str | None = None

    def load(self) -> bool:
        """Load YOLO weights from local models dir or download via Ultralytics."""
        try:
            from ultralytics import YOLO
        except Exception as exc:
            self.load_error = (
                f"Ultralytics YOLO is not installed or failed to import: {exc}. "
                "Install dependencies using: pip install ultralytics lap"
            )
            logger.error(self.load_error)
            return False

        settings.ensure_directories()
        target_path = settings.models_path / self.model_name

        try:
            if target_path.exists():
                logger.info("Loading local YOLO weights from %s", target_path)
                self.model = YOLO(str(target_path))
                self.model_path = str(target_path)
            else:
                logger.info("Attempting to load/download YOLO model '%s'", self.model_name)
                self.model = YOLO(str(target_path))
                self.model_path = str(target_path)
            self.is_loaded = True
            self.load_error = None
            return True
        except Exception as exc:
            self.load_error = (
                f"Failed to load or download YOLO weights '{self.model_name}': {exc}. "
                f"Ensure internet access is available once, or manually place '{self.model_name}' "
                f"inside '{settings.models_path}'."
            )
            logger.error(self.load_error)
            self.is_loaded = False
            return False

    def detect_and_track(self, frame: np.ndarray) -> list[DetectedVehicle]:
        """Run YOLO detection + ByteTrack tracking on a single BGR video frame."""
        if not self.is_loaded or self.model is None:
            raise RuntimeError(self.load_error or "YOLO model is not loaded.")

        results = self.model.track(
            source=frame,
            persist=True,
            tracker=self.tracker,
            conf=self.confidence_threshold,
            classes=list(VEHICLE_CLASS_MAP.keys()),
            verbose=False,
        )

        detections: list[DetectedVehicle] = []
        if not results:
            return detections

        res = results[0]
        boxes = getattr(res, "boxes", None)
        if boxes is None or len(boxes) == 0:
            return detections

        ids = boxes.id
        xyxy = boxes.xyxy.cpu().numpy()
        confs = boxes.conf.cpu().numpy()
        clss = boxes.cls.cpu().numpy().astype(int)
        track_ids = ids.int().cpu().numpy() if ids is not None else [None] * len(xyxy)

        for idx in range(len(xyxy)):
            cls_id = int(clss[idx])
            vehicle_class = VEHICLE_CLASS_MAP.get(cls_id)
            if vehicle_class is None:
                continue

            raw_id = track_ids[idx]
            if raw_id is None:
                # Skip untracked boxes when persistent tracking is requested
                continue

            x1, y1, x2, y2 = [float(v) for v in xyxy[idx]]
            cx = (x1 + x2) / 2.0
            cy = (y1 + y2) / 2.0
            detections.append(
                DetectedVehicle(
                    tracking_id=int(raw_id),
                    vehicle_class=vehicle_class,
                    confidence=float(confs[idx]),
                    bbox=(x1, y1, x2, y2),
                    centroid=(cx, cy),
                )
            )

        return detections
