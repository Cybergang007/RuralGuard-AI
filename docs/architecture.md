# RuralGuard AI — System Architecture

## High-Level Design

RuralGuard AI separates its React dashboard frontend, FastAPI REST API backend, computer-vision inference pipeline, and SQLite persistence layer so each component can be developed, tested, and demonstrated independently.

```
┌──────────────────────────┐        REST / JSON / Multipart        ┌──────────────────────────┐
│  React + TypeScript      │ ────────────────────────────────────► │  FastAPI Backend         │
│  Vite + Tailwind CSS     │ ◄──────────────────────────────────── │  Pydantic + SQLAlchemy   │
│  Recharts + Lucide       │        Video / Evidence Streams       │  Background Tasks        │
└──────────────────────────┘                                       └────────────┬─────────────┘
                                                                                │
                                                       ┌────────────────────────┴────────────────────────┐
                                                       ▼                                                 ▼
                                       ┌──────────────────────────────┐                  ┌──────────────────────────────┐
                                       │  AI Vision & Speed Pipeline  │                  │  SQLite Database             │
                                       │  • OpenCV VideoCapture       │                  │  • MonitoringZone            │
                                       │  • Ultralytics YOLOv8        │                  │  • UploadedVideo             │
                                       │  • ByteTrack Persistent IDs  │                  │  • VehicleDetection          │
                                       │  • Homography / Linear Scale │                  │  • SpeedMeasurement          │
                                       │  • Violation & Alert Engine  │                  │  • SpeedViolation (UQ)       │
                                       └──────────────────────────────┘                  │  • Alert & SystemSetting     │
                                                                                         └──────────────────────────────┘
```

## Security & Reliability Controls
- Strict video extension whitelist (`.mp4`, `.avi`, `.mov`) and max upload size enforcement (`MAX_UPLOAD_SIZE_MB`).
- Filename sanitization and `safe_resolve_child()` checks preventing path traversal.
- Uploaded and processed videos are served through validated API endpoints instead of unrestricted static filesystem mounts.
- Database unique constraint `uq_violation_video_track` on `(video_id, tracking_id)` prevents duplicate violations even under concurrent writes.
- Explicit separation of seeded demonstration records (`is_demo=True`) and real AI inference outputs (`is_demo=False`).
