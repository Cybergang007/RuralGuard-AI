# RuralGuard AI — Detection, Calibration & Risk Methodology

## 1. Vehicle Detection and Tracking
- Model: Ultralytics YOLOv8 (`yolov8n.pt` default, configurable via `yolo_model_name` setting).
- Filtered COCO vehicle classes: `2: car`, `3: motorcycle`, `5: bus`, `7: truck`.
- Tracker: ByteTrack (`bytetrack.yaml`) via `model.track(persist=True, ...)` assigning persistent integer tracking IDs across consecutive frames.
- No mock detection fallback: if Ultralytics or weights fail to load, processing records `status=failed`, `detection_mode=yolo_unavailable`, and creates a `processing_failure` alert with setup guidance.

## 2. Calibrated Speed Estimation
Raw pixel displacements are **never** treated as meters. Every estimate uses an explicit calibration transform:

1. **Known-Distance Linear Mode (`linear_ppm`):** operator supplies two points `R1, R2` on the frame and their measured real-world distance `D` in meters, yielding `pixels_per_meter = ||R2 - R1|| / D`.
2. **4-Point Perspective Homography (`homography`):** operator selects 4 coplanar road corners forming a known rectangle `(width_m × length_m)`. OpenCV computes `cv2.getPerspectiveTransform(src, dst)` to project image centroids onto world-plane meters, compensating for camera perspective.

Speed calculation:
$$\text{Speed (km/h)} = \frac{\text{Distance (meters)}}{\text{Time (seconds)}} \times 3.6$$

Final per-track speed blends `0.6 × direct_speed + 0.4 × median_segment_speed` to suppress bounding-box jitter. Estimates are flagged `is_reliable=False` when:
- Fewer than 4 tracked frames exist,
- Observation duration `< 0.20 s`,
- Total displacement `< 0.40 m`,
- Estimated speed `< 2 km/h` or `> 190 km/h`, or
- Segment speed variance (`std / median`) exceeds `0.65`.

## 3. Violation Classification
Configurable via Settings:
- `normal`: `estimated_speed <= speed_limit`
- `warning`: `speed_limit < estimated_speed < speed_limit + critical_excess_kmh`
- `critical`: `estimated_speed >= speed_limit + critical_excess_kmh`

## 4. Transparent Risk Scoring (Prototype Index)
For each `MonitoringZone`, a 0–100 prototype score combines:
- Speeding frequency (`35%`)
- Violation volume including critical weighting (`25%`)
- Traffic volume (`15%`)
- Pedestrian activity category (`15%`)
- Optional operator-supplied historical incident count (`10%`) — if omitted (`None`), weights are renormalized across the other 4 indicators without fabricating incident history.
