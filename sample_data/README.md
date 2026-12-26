# Sample Data Instructions

RuralGuard AI ships with **two safe demonstration options** so the app is ready to present even without a live roadside camera:

## 1. Seeded Dashboard `DEMO DATA`
On first backend startup (with `SEED_DEMO_DATA=true`), the SQLite database is populated with clearly labeled `DEMO DATA` records (`is_demo=True`):
- 5 rural monitoring zones (School Crossing, Market Junction, Blind Curve, Bridge Approach, Outer Highway Straight)
- Calibrated example speed measurements and violations
- Sample dashboard alerts
- **No fabricated accident history** (`historical_incidents` is left `None`)

You can regenerate or remove these records anytime in **Settings → Demonstration Dataset**.

## 2. Testing Real YOLOv8 Video Analysis
To demonstrate real computer vision inference:
1. Obtain a short (10–30 s) MP4 clip of road traffic (fixed camera view works best for speed estimation). Good open sources include Pexels/Pixabay highway traffic clips or dash-free roadside CCTV samples.
2. Open **Video Analysis** in the RuralGuard AI dashboard.
3. Upload the `.mp4` / `.avi` / `.mov` file.
4. Click 2 points (Linear Known Distance) or 4 road corners (Perspective Homography) on the preview frame.
5. Click **Start AI Detection** to run genuine YOLOv8 + ByteTrack inference and inspect the annotated output video, tracked IDs, speed estimates, and saved violation evidence frames.

> **Accuracy Tip:** For the best speed estimates, use a stationary elevated roadside camera looking down a straight road segment with known lane width (~3.5 m per lane) or dashed line spacing (~3–6 m).
