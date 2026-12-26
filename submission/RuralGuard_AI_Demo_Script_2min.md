# RuralGuard AI — 2-Minute Demo Video Script (Card 03)

**Maximum duration:** `2:00` (120 seconds strictly — aim for `1:50`–`1:55`).  
**Format:** Screen recording of the **working product** (no slides during the demo!).  
**Upload:** Google Drive → set permission to **"Anyone with the link can view"** → verify in an Incognito window.

---

## Segment 1 — First 20 Seconds (`0:00 – 0:20`): The Problem
**Visual:** Show a quick real rural road / school crossing clip (or open RuralGuard AI's **Risk Zones** page showing rural school crossings, market junctions, and blind curves).  
**Voiceover (~45 words):**
> "In India, over-speeding contributes to 68.1% of road crash deaths, and over 40% occur on rural, district, and local roads. Near village school crossings and market junctions, there is rarely continuous speed monitoring. Highway engineers lack data to know *where* and *when* to intervene."

---

## Segment 2 — Next 70 Seconds (`0:20 – 1:30`): The Working Product
**Visual (continuous screen recording of `http://127.0.0.1:5173`):**
1. **`0:20 – 0:32` Overview:** Show top status bar (`SYS ONLINE`, `yolov8n.pt READY`, `MODE: DEMO DATASET`), `M-01`–`M-05` metric strip, `02 Detection Intelligence`, and `03 Zone Risk Priority` (`P1` NH-48 Village School Crossing `82.8`). Point out the explicit `DEMO DATASET` tag showing honest separation from real detections.
2. **`0:32 – 0:58` Video Analysis (Core AI Proof):** Open **Video Analysis**. Upload a short 10–20s fixed-camera traffic `.mp4`. Click 2 linear points (or 4 road-plane homography corners) right on the video frame to calibrate real-world meters. Click **Run detection**. Show the live progress bar and play back the annotated YOLOv8 + ByteTrack output video with bounding boxes, persistent Track IDs, and estimated speeds.
3. **`0:58 – 1:15` Violations & Evidence:** Open **Violations**, filter by `Critical`, sort by `Excess`, and click a row to open the **ViolationModal** showing the calibrated speed, limit, excess, calibration method, and captured evidence frame (step Next/Prev).
4. **`1:15 – 1:30` Risk Zones & Reports:** Open **Risk Zones**, expand **NH-48 Village School Crossing** to show transparent factor points (zero fabricated accident history). Briefly click **Reports → Export CSV** to show authority-ready output.

**Voiceover (~160 words):**
> "This is RuralGuard AI — a working decision-support platform built with FastAPI, YOLOv8, ByteTrack, SQLite, and React.
> First, on Overview, we clearly distinguish seeded demo data from live AI measurements.
> In Video Analysis, operators upload any standard roadside MP4 clip, click two linear markers or four perspective homography corners right on the video frame to map pixels to real meters, and run real YOLOv8 plus ByteTrack tracking. The system assigns persistent Track IDs, estimates speed using distance over time, flags unreliable estimates, and renders an annotated output video.
> In Violations, every exceedance is deduplicated per vehicle track, with severity filters, Next/Previous investigation controls, and captured evidence snapshots.
> In Risk Zones, our 0-to-100 risk score is completely transparent — no accident history is ever fabricated. Operators can export authority-ready CSV or JSON briefings in one click."

---

## Segment 3 — Last 30 Seconds (`1:30 – 2:00`): Impact & What Happens Next
**Visual:** Return briefly to **Analytics** (showing hourly violation spikes & speed distribution) or **Settings** (AI model diagnostics: `yolov8n.pt` ready, adjustable limits & thresholds).  
**Voiceover (~65 words):**
> "RuralGuard AI turns affordable camera footage into measurable road safety outcomes — tracking mean speed, violation rate, and peak risk hours so local authorities can place signage, speed breakers, and patrols where they save the most lives. Next, we'll validate accuracy against certified radar on two rural crossings and deploy live RTSP edge processing. Predict Risk. Control Speed. Save Lives."
