# RuralGuard AI

**Tagline:** *Predict Risk. Control Speed. Save Lives.*

---

## 1. Theme and Problem

**Challenge Theme:** Safer Speeds on Rural Roads and Highways.

Rural roads and highways experience severe speeding risks near village school crossings, local markets, blind curves, bridge approaches, and unlit intersections. Manual enforcement and occasional speed checks cannot deliver continuous monitoring or location-based traffic safety intelligence.

## 2. Solution Overview

**RuralGuard AI** is a full-stack road safety decision-support prototype combining a **React + TypeScript + Tailwind CSS** command dashboard with a **FastAPI + SQLAlchemy (SQLite)** backend and real **OpenCV + Ultralytics YOLOv8 + ByteTrack** vehicle detection, tracking, and calibrated speed estimation.

> **Important Prototype Notice:** RuralGuard AI is a decision-support prototype. It does **not** directly control vehicle speeds, automatically prevent accidents, or replace certified law-enforcement radar/lidar devices. All displayed speeds are calibrated video estimates requiring field validation prior to real-world deployment.

### Key Capabilities
- **Real AI Vehicle Detection & Tracking:** Detects `car`, `motorcycle`, `bus`, and `truck` classes via pretrained YOLOv8 and assigns persistent tracking IDs with ByteTrack.
- **Calibrated Speed Estimation:** Supports both **2-point known-distance linear scaling** (`pixels/meter`) and **4-point perspective-aware homography** (`cv2.getPerspectiveTransform`). Unreliable tracks (too few frames, short duration, excessive jitter, missing calibration, or unrealistic speeds) are explicitly flagged.
- **Speed Violation & Alert Engine:** Deduplicates violations per `(video_id, tracking_id)` using a database unique constraint, saves annotated evidence frame snapshots, classifies severity (`warning` / `critical`) using configurable thresholds, and creates dashboard notifications.
- **Transparent Risk Zone Scoring:** Ranks rural monitoring zones using speeding frequency, violation count, traffic volume, pedestrian activity, and optional operator-supplied incident history — **never fabricating accident history**.
- **Explicit Data Provenance:** Seeded sample records are clearly flagged as **`DEMO DATA`** (`is_demo=True`), completely separated from real AI video-processing records (`is_demo=False`).

---

## 3. How It Works

```
Road Video (MP4/AVI/MOV)
   │
   ▼
FastAPI Upload & Validation (safe filenames, size limit, OpenCV metadata probe)
   │
   ▼
Background Worker: OpenCV Frame Reader + Ultralytics YOLOv8 + ByteTrack
   │
   ├─► Persistent Track IDs + Bounding Boxes + Centroids
   │
   ▼
Calibrated Speed Estimator (Linear px/m OR 4-Point Road Homography)
   │   Speed (km/h) = Distance (meters) / Time (seconds) × 3.6
   │
   ▼
Violation & Alert Engine (configurable limits, deduplication, evidence JPG)
   │
   ▼
SQLite Database ──► REST APIs ──► React Command Center Dashboard
```

---

## 4. Setup and Run

### Prerequisites
- **Python 3.11+** (tested on Python 3.12.4)
- **Node.js 18+** and **npm**

### Backend Setup
```powershell
cd RuralGuard-AI\backend
python -m pip install -r requirements.txt
copy .env.example .env
```

*(On Windows with multiple Python installs, invoke your Python 3.12 executable directly, e.g. `py -3.12 -m pip install -r requirements.txt`.)*

### AI Model Setup (`yolov8n.pt`)
Ultralytics automatically downloads `yolov8n.pt` on first processing run if internet access is available. To pre-download manually into `backend/models/yolov8n.pt`:
```powershell
python -c "from pathlib import Path; from ultralytics import YOLO; d=Path('models'); d.mkdir(exist_ok=True); YOLO(str(d/'yolov8n.pt'))"
```

If model loading fails, the backend explicitly reports `yolo_unavailable` with setup guidance and **never** silently substitutes mock detections.

### Run Backend
```powershell
cd RuralGuard-AI\backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
- API Root: `http://127.0.0.1:8000`
- Health Check: `http://127.0.0.1:8000/api/health`
- Interactive Swagger Docs: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### Run Frontend
```powershell
cd RuralGuard-AI\frontend
npm install
npm run dev
```
Open `http://localhost:5173`. Vite proxies `/api` requests automatically to `http://127.0.0.1:8000`.

### Production Frontend Build
```powershell
cd RuralGuard-AI\frontend
npm run build
```

---

## 5. Data or Components

| Component | Purpose |
|---|---|
| `backend/app/ai/detector.py` | Ultralytics YOLOv8 + ByteTrack wrapper (COCO vehicle classes 2, 3, 5, 7) |
| `backend/app/services/speed_estimator.py` | Linear & 4-point homography calibrated speed engine with reliability flagging |
| `backend/app/services/violation_engine.py` | Threshold comparison, severity classification, duplicate prevention, alerts |
| `backend/app/services/risk_engine.py` | Transparent prototype risk index without fabricated accident data |
| `backend/app/services/video_processor.py` | Background pipeline, annotated MP4 rendering, evidence snapshot capture |
| `backend/app/database/seed.py` | Clearly labeled `DEMO DATA` generator (`is_demo=True`) |
| `frontend/src/pages/*` | 8 dashboard pages: Overview, Live Monitoring, Video Analysis, Violations, Risk Zones, Analytics, Reports, Settings |

### Video Processing & Speed Calibration Instructions
1. Open **Video Analysis** in the dashboard.
2. Upload an `MP4`, `AVI`, or `MOV` road clip (max 200 MB).
3. Select a monitoring zone (auto-loads its speed limit & calibration profile) or set custom values.
4. Click **reference points directly on the extracted video frame**:
   - **Known Distance (Linear):** click 2 road markers separated by a measured distance in meters.
   - **4-Point Perspective (Homography):** click 4 corners of a flat rectangular road patch (top-left, top-right, bottom-right, bottom-left) and enter real-world width & length in meters.
5. Click **Start AI Detection** to run real YOLOv8 + ByteTrack processing, monitor progress, play the annotated output video, and inspect tracked vehicles & evidence frames.

---

## 6. Architecture & API Overview

See [docs/architecture.md](docs/architecture.md) and [docs/methodology.md](docs/methodology.md).

Core REST endpoints:
- `GET /api/health` — system health & YOLO readiness
- `GET /api/dashboard/summary` & `GET /api/dashboard/trends`
- `POST /api/videos/upload`, `GET /api/videos`, `GET /api/videos/{id}`, `POST /api/videos/{id}/process`, `GET /api/videos/{id}/status`
- `GET /api/videos/{id}/stream/raw`, `GET /api/videos/{id}/stream/processed`, `GET /api/videos/{id}/frame-preview`
- `GET /api/vehicles`, `GET /api/violations`, `GET /api/violations/{id}`, `GET /api/violations/{id}/evidence`
- `GET /api/risk-zones`, `POST /api/risk-zones`, `PUT /api/risk-zones/{id}`, `DELETE /api/risk-zones/{id}`
- `GET /api/analytics/overview`, `GET /api/reports/export?format=csv|json`
- `GET /api/alerts`, `PUT /api/alerts/{id}/acknowledge`
- `GET /api/settings`, `PUT /api/settings`, `POST /api/settings/demo-data/reseed`, `DELETE /api/settings/demo-data/clear`

---

## 7. Results and Testing

Run backend tests:
```powershell
cd RuralGuard-AI\backend
python -m pytest -v
```

Test coverage includes:
- API health & SQLite initialization
- Seed data `DEMO DATA` labeling & idempotency
- Speed calculation formula (`Distance / Time × 3.6`)
- Linear reference-line & 4-point homography calibration math
- Unreliable track flagging & missing calibration handling
- Speed limit comparison, severity classification, and duplicate violation prevention
- Transparent risk scoring without fabricated incidents
- Upload validation (invalid extension, empty file), 404 handling, CRUD & CSV export

### Verified Results & Conditions
- **Backend tests:** `13 / 13 passed` in `1.82s` (`pytest -v`, Python 3.12.4)
- **Production frontend build:** `tsc -b && vite build` passed in `4.91s` (`dist/assets/index-CRMH_she.js`, `221.69 kB` gzipped)
- **Live AI pipeline check:** `yolov8n.pt` (`6.2 MB`, CPU) loaded cleanly and executed `ByteTrack` tracking via `VehicleDetector.detect_and_track()`
- **Browser QA:** all 8 routes verified at `1440×900` desktop & `390×844` mobile with `0` console errors and `0` HTTP 4xx/5xx responses across `50` requests
- **Demo dataset snapshot (explicitly labeled `DEMO DATA`, `is_demo=True`):** `153` vehicles, `42` violations (`27.5%`), `47.9 km/h` avg est. speed across `5` rural monitoring zones (no fabricated incident history)

### Where It Fails (Known Failure Modes)
- **Unanchored / shaking cameras:** handheld or wind-shaken cameras distort calibration transforms and trigger high segment-variance flags (`is_reliable=False`).
- **Extreme low light, glare, fog, or heavy rain:** headlight bloom and motion blur reduce YOLOv8 recall and break ByteTrack track IDs.
- **Heavy occlusion:** a bus or truck blocking a motorcycle across consecutive frames can split one pass into multiple track IDs.
- **Steep camera angles without homography:** using the 2-point linear scale on strongly foreshortened views introduces depth error; operators should use 4-point homography.
- **Not certified enforcement:** monocular estimates are for safety screening only and must be benchmarked against radar/lidar before field enforcement.

### Screenshots
> Live screenshot captured in `docs/RuralGuard_AI_Presentation.pptx` and `submission/RuralGuard_AI_Pitch_Deck.pptx`. Add additional images under `docs/screenshots/` as needed.

---

## 8. Limitations & Future Improvements

### Current Limitations
- Single-camera monocular speed estimation is sensitive to perspective distortion, camera vibration, occlusion, and low-light blur.
- Prototype mode uses dashboard notifications only (no SMS, WhatsApp, or police dispatch integration).
- Browser playback of OpenCV `mp4v` output works best when `ffmpeg` (`libx264`) is installed on `PATH` for H.264 transcoding.
- No live RTSP roadside camera stream ingestion yet; users analyze uploaded video clips.

### Future Improvements
- RTSP/ONVIF live edge stream ingestion with Jetson/edge deployment.
- Automatic camera calibration using lane markings and vanishing points.
- License plate OCR with privacy-preserving redaction where legally authorized.
- Multi-camera corridor travel-time speed averaging.
- PostgreSQL + TimescaleDB migration for multi-district scaling.

---

## 9. Demo and Pitch Links

- **Live Demo Video:** https://drive.google.com/file/d/1EmARxv-26wJsTt003IwJb_JMRlK4dhKU/view?usp=drivesdk
- **Pitch Deck:** 
- **Hackathon Submission Page:** https://unstop.com/competitions/1849206/submission/1738166 

## 10. Team

- RITHIK R - AI & Backend Developer
- VARUN P -  Frontend & Product Developer

---

*Licensed under the MIT License — see [LICENSE](LICENSE).*
