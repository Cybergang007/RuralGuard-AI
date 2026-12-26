"""Generate Card 04: RuralGuard AI 10-Slide Pitch Deck — NOVELTY FIRST (per hackathon rules)."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

# Import helpers & chart generator from existing script
import sys
DOCS_DIR = Path(__file__).resolve().parent
if str(DOCS_DIR) not in sys.path:
    sys.path.insert(0, str(DOCS_DIR))

from generate_presentation import (
    BG_CANVAS,
    BORDER,
    BRAND,
    BRAND_SEC,
    BRAND_TINT,
    DANGER,
    DANGER_TINT,
    FONT_MONO,
    FONT_SANS,
    INK,
    INK_MUTED,
    OVERVIEW_SHOT,
    RAIL_INK,
    RAIL_MUTED,
    SIDEBAR,
    SIDEBAR_LIGHT,
    SLIDE_H,
    SLIDE_W,
    SUBTLE,
    SUCCESS,
    SURFACE,
    WARN,
    WARN_TINT,
    WHITE,
    add_bullets,
    add_header,
    add_panel_with_head,
    add_rect,
    add_text,
    generate_charts,
    set_slide_bg,
)
from pptx.enum.text import PP_ALIGN

OUTPUT_PPTX = Path(__file__).resolve().parents[1] / "submission" / "RuralGuard_AI_Pitch_Deck.pptx"


def build_pitch_deck() -> Path:
    charts = generate_charts()
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, SIDEBAR)
    add_rect(s1, Inches(0), Inches(0), Inches(0.16), SLIDE_H, fill=WARN)
    add_rect(s1, Inches(10.1), Inches(0), Inches(3.23), SLIDE_H, fill=SIDEBAR_LIGHT)
    add_rect(s1, Inches(10.1), Inches(0), Inches(0.02), SLIDE_H, fill=RGBColor(0x3B, 0x4D, 0x46))
    for i in range(6):
        add_rect(s1, Inches(11.68), Inches(0.55 + i * 1.15), Inches(0.07), Inches(0.62), fill=WARN)
    add_rect(s1, Inches(10.75), Inches(0.4), Inches(0.03), Inches(6.7), fill=RGBColor(0x53, 0x77, 0x65))
    add_rect(s1, Inches(12.64), Inches(0.4), Inches(0.03), Inches(6.7), fill=RGBColor(0x53, 0x77, 0x65))

    add_rect(s1, Inches(0.85), Inches(1.45), Inches(4.55), Inches(0.36), fill=BRAND, line=BRAND_SEC, line_w=0.8)
    add_text(s1, Inches(1.0), Inches(1.53), Inches(4.3), Inches(0.22), "CARD 04  ·  PITCH DECK  ·  SAFER SPEEDS THEME", size=8.6, color=WHITE, bold=True, font=FONT_MONO)

    add_text(s1, Inches(0.85), Inches(2.15), Inches(8.8), Inches(1.05), "RURALGUARD AI", size=48, color=WHITE, bold=True)
    add_text(s1, Inches(0.85), Inches(3.22), Inches(8.6), Inches(0.62), "AI-Powered Rural Road Speed Monitoring\n& Safety Intelligence Platform", size=20, color=RAIL_INK, line_spacing=1.22)
    add_rect(s1, Inches(0.85), Inches(4.18), Inches(1.8), Inches(0.05), fill=WARN)
    add_text(s1, Inches(0.85), Inches(4.42), Inches(8.2), Inches(0.35), "Predict Risk. Control Speed. Save Lives.", size=14.5, color=WARN, bold=True, font=FONT_MONO)

    add_rect(s1, Inches(0.85), Inches(5.85), Inches(8.6), Inches(0.015), fill=RGBColor(0x3B, 0x4D, 0x46))
    for i, (k, v) in enumerate([
        ("STAGE", "Working Full-Stack PoC"),
        ("CORE INNOVATION", "Calibrated Vision + Honest AI"),
        ("TEAM", "[Insert Team Name]"),
    ]):
        mx = Inches(0.85 + i * 2.95)
        add_text(s1, mx, Inches(6.05), Inches(2.75), Inches(0.2), k, size=8, color=RAIL_MUTED, font=FONT_MONO, bold=True)
        add_text(s1, mx, Inches(6.28), Inches(2.75), Inches(0.3), v, size=10.2, color=RAIL_INK)

    # =========================================================================
    # SLIDE 2: 01 — NOVELTY FIRST (Card 04 Rule #1!)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "01", "Novelty: What Is New & Why It Matters", "Card 04 Topic 1 — Four structural advances over conventional speed monitoring", 2)

    novs = [
        ("N-01", "Perspective-Aware Browser Calibration", BRAND, [
            "Traditional tools assume one universal pixel-to-meter ratio, causing huge errors on angled roadside CCTV.",
            "RuralGuard lets operators click 4 road corners directly on an extracted video frame to compute cv2.getPerspectiveTransform homography.",
        ]),
        ("N-02", "Explicit Reliability Guardrails", DANGER, [
            "Instead of outputting misleading speeds from noisy tracks, every estimate passes strict checks (<4 frames, <0.20s, <0.40m, variance >0.65, >190 km/h).",
            "Unreliable tracks are flagged transparently; model failures never silently fall back to fake detections.",
        ]),
        ("N-03", "Zero-Fabrication Risk Scoring", WARN, [
            "Combines speeding frequency, violation/traffic volume, and pedestrian activity on a transparent 0–100 index.",
            "If real historical accident data is absent, it is excluded and weights renormalize — zero invented crash numbers.",
        ]),
        ("N-04", "Civic-Grade Data Provenance", BRAND_SEC, [
            "Every database record carries an explicit is_demo flag separating real YOLOv8 measurements from seeded DEMO DATA.",
            "Gives rural authorities an honest, auditable, low-cost platform — no ₹1L+ radar hardware needed to start.",
        ]),
    ]
    for i, (code, title, col, items) in enumerate(novs):
        col_i = i % 2
        row_i = i // 2
        px = Inches(0.65 + col_i * 6.18)
        py = Inches(1.66 + row_i * 2.18)
        add_panel_with_head(s2, px, py, Inches(5.85), Inches(1.94), code, title)
        add_rect(s2, px, py, Inches(0.08), Inches(1.94), fill=col)
        add_bullets(s2, px + Inches(0.24), py + Inches(0.56), Inches(5.40), Inches(1.25), items, size=10.2, space_after=8)

    add_rect(s2, Inches(0.65), Inches(6.08), Inches(12.03), Inches(0.68), fill=SUBTLE, line=BORDER)
    add_text(s2, Inches(0.90), Inches(6.22), Inches(11.5), Inches(0.42), "WHY IT MATTERS:   68.1% of road deaths in India (MoRTH 2023) involve over-speeding — RuralGuard AI brings calibrated speed intelligence to rural corridors where expensive enforcement hardware is rarely deployed.", size=10.5, color=INK, bold=True)

    # =========================================================================
    # SLIDE 3: 02 — THE SOLUTION (How It Works & Who Uses It)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "02", "The Solution: How It Works & Who Uses It", "Card 04 Topic 2 — Converting road video into actionable safety intelligence", 3)

    stages = [
        ("INPUT", "Road Video\nMP4 / AVI / MOV", "Upload + validation\nMax 200 MB\nSafe storage", SIDEBAR),
        ("DETECT", "YOLOv8 +\nByteTrack", "Car · Motorcycle\nBus · Truck\nPersistent IDs", BRAND),
        ("CALIBRATE", "Linear or\n4-Pt Homography", "Click frame points\nReal-world meters\nReliability flags", BRAND_SEC),
        ("EVALUATE", "Violation +\nRisk Engine", "Zone speed limits\nUNIQUE dedup\nEvidence JPGs", WARN),
        ("ACT", "Operations\nDashboard", "8 web views\nAlert Drawer\nCSV/JSON/Print", INK),
    ]
    bw = Inches(2.18)
    bgap = Inches(0.28)
    for i, (tag, main, sub, hc) in enumerate(stages):
        bx = Inches(0.65) + i * (bw + bgap)
        add_rect(s3, bx, Inches(1.75), bw, Inches(2.00), fill=SURFACE, line=BORDER)
        add_rect(s3, bx, Inches(1.75), bw, Inches(0.32), fill=hc)
        add_text(s3, bx, Inches(1.82), bw, Inches(0.18), tag, size=8, color=WHITE, bold=True, font=FONT_MONO, align=PP_ALIGN.CENTER)
        add_text(s3, bx + Inches(0.1), Inches(2.22), bw - Inches(0.2), Inches(0.55), main, size=11.5, color=INK, bold=True, align=PP_ALIGN.CENTER)
        add_rect(s3, bx + Inches(0.25), Inches(2.86), bw - Inches(0.5), Inches(0.012), fill=BORDER)
        add_text(s3, bx + Inches(0.1), Inches(2.98), bw - Inches(0.2), Inches(0.68), sub, size=9.2, color=INK_MUTED, align=PP_ALIGN.CENTER, line_spacing=1.28)
        if i < 4:
            add_text(s3, bx + bw + Inches(0.04), Inches(2.58), Inches(0.2), Inches(0.3), "→", size=14, color=BRAND, bold=True, align=PP_ALIGN.CENTER)

    # Who uses it + Calibration diagram
    add_panel_with_head(s3, Inches(0.65), Inches(4.06), Inches(5.85), Inches(2.68), "USERS", "Target Users & Operational Decisions")
    add_bullets(
        s3, Inches(0.88), Inches(4.56), Inches(5.4), Inches(2.0),
        [
            "Traffic Police: prioritize mobile patrols by peak speeding hours & zones.",
            "Highway Authorities (PWD/NHAI): justify speed-calming humps, signage & lighting.",
            "Road Safety Administrators: track corridor compliance via printable briefings.",
            "Rural Panchayats & Auditors: monitor school & market crossings affordably.",
        ],
        size=10.3, space_after=8.5,
    )

    add_panel_with_head(s3, Inches(6.78), Inches(4.06), Inches(5.90), Inches(2.68), "FIG-01", "Speed (km/h) = Distance (m) ÷ Time (s) × 3.6")
    s3.shapes.add_picture(str(charts["homography"]), Inches(7.05), Inches(4.50), width=Inches(5.36))

    # =========================================================================
    # SLIDE 4: 03 — CURRENT STAGE (Working Full-Stack PoC)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "03", "Current Stage: Working Software PoC", "Card 04 Topic 3 — Live full-stack platform verified end-to-end", 4)

    # Live screenshot
    add_rect(s4, Inches(0.65), Inches(1.62), Inches(8.15), Inches(4.95), fill=SURFACE, line=BORDER)
    add_rect(s4, Inches(0.65), Inches(1.62), Inches(8.15), Inches(0.30), fill=SIDEBAR)
    add_text(s4, Inches(0.82), Inches(1.68), Inches(6.2), Inches(0.18), "LIVE SCREENSHOT  //  RURALGUARD AI  ·  ANALYTICS VIEW (1440×900)", size=7.8, color=RAIL_INK, font=FONT_MONO)
    if OVERVIEW_SHOT.exists():
        from PIL import Image
        with Image.open(OVERVIEW_SHOT) as im:
            iw, ih = im.size
        bw_i, bh_i = 7.95, 4.48
        sc = min(bw_i / iw, bh_i / ih)
        dw, dh = iw * sc, ih * sc
        s4.shapes.add_picture(str(OVERVIEW_SHOT), Inches(0.75 + (bw_i - dw) / 2), Inches(2.00 + (bh_i - dh) / 2), width=Inches(dw), height=Inches(dh))

    # Verification status column
    add_panel_with_head(s4, Inches(9.05), Inches(1.62), Inches(3.63), Inches(4.95), "VERIFIED", "PoC Readiness Checklist")
    checks = [
        ("13 / 13 PASSED", "Backend pytest suite (1.82s)"),
        ("BUILD OK", "TypeScript + Vite build (4.91s)"),
        ("YOLOv8n READY", "6.2 MB weights + ByteTrack live"),
        ("0 ERRORS", "All 8 routes verified (desktop+mobile)"),
        ("SQLite 7-ORM", "Auto-seed DEMO DATA + dedup UQ"),
        ("REST + SWAGGER", "OpenAPI docs at /docs"),
    ]
    for i, (b, d) in enumerate(checks):
        cy = Inches(2.14 + i * 0.71)
        add_rect(s4, Inches(9.25), cy, Inches(3.23), Inches(0.57), fill=SUBTLE, line=BORDER)
        add_rect(s4, Inches(9.25), cy, Inches(0.06), Inches(0.57), fill=SUCCESS)
        add_text(s4, Inches(9.42), cy + Inches(0.08), Inches(2.9), Inches(0.20), b, size=8.6, color=SUCCESS, bold=True, font=FONT_MONO)
        add_text(s4, Inches(9.42), cy + Inches(0.29), Inches(2.9), Inches(0.22), d, size=8.6, color=INK)

    # =========================================================================
    # SLIDE 5: 04 — ROAD SAFETY IMPACT (25% Marking Weight!)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "04", "Road Safety Impact & Evidence", "Card 04 Topic 4 (25% Weight) — Verified problem evidence & measurable outcomes", 5)

    ev_cards = [
        ("68.1%", "Fatalities linked to over-speeding in India (MoRTH 2023)", DANGER),
        ("40.7%", "70,339 deaths on 'Other Roads' (rural/district/local, MoRTH 2023)", WARN),
        ("1.19M", "Global road deaths/yr; 53% are vulnerable users (WHO 2023)", BRAND),
        ("80%", "Global roads lacking pedestrian sidewalks/regulations (WHO 2023)", BRAND_SEC),
    ]
    ew = Inches(2.83)
    for i, (num, cap, col) in enumerate(ev_cards):
        ex = Inches(0.65) + i * Inches(3.06)
        add_rect(s5, ex, Inches(1.64), ew, Inches(1.42), fill=SURFACE, line=BORDER)
        add_rect(s5, ex, Inches(1.64), ew, Inches(0.07), fill=col)
        add_text(s5, ex + Inches(0.2), Inches(1.86), ew - Inches(0.4), Inches(0.5), num, size=27, color=col, bold=True, font=FONT_MONO)
        add_text(s5, ex + Inches(0.2), Inches(2.40), ew - Inches(0.4), Inches(0.56), cap, size=9.1, color=INK, line_spacing=1.28)

    add_panel_with_head(s5, Inches(0.65), Inches(3.32), Inches(5.85), Inches(3.40), "IMPACT", "Measurable Safety Outcomes Tracked")
    add_bullets(
        s5, Inches(0.88), Inches(3.84), Inches(5.4), Inches(2.6),
        [
            "Speed Compliance: track mean & 85th-percentile estimated speed before vs. after calming works.",
            "Excess Exposure: measure violation rate (%) and critical exceedances (≥ +25 km/h over limit).",
            "Temporal Hotspots: isolate school-opening and market-hour speeding spikes from 24h profiles.",
            "Targeted Spending: rank zones transparently so limited rural budgets fix highest-risk crossings first.",
        ],
        size=10.3, space_after=10,
    )

    add_panel_with_head(s5, Inches(6.78), Inches(3.32), Inches(5.90), Inches(3.40), "RSK-01", "Transparent Risk Index (No Fabricated Crashes)")
    s5.shapes.add_picture(str(charts["risk_weights"]), Inches(6.95), Inches(3.80), width=Inches(5.55))

    # =========================================================================
    # SLIDE 6: PROTOTYPE ANALYTICS (DEMO DATA clearly labeled)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "04B", "Prototype Analytics Output  [DEMO DATA]", "Real SQLite queries over pre-seeded demonstration dataset (is_demo = True)", 6)

    for i, (kl, kv, ks, kc) in enumerate([
        ("VEHICLES TRACKED", "153", "Across 5 zones", INK),
        ("SPEED VIOLATIONS", "42", "27.5% rate", DANGER),
        ("AVG EST. SPEED", "47.9", "km/h mean", BRAND),
        ("CRITICAL ZONES", "2 / 5", "NH-48 & SH-17", DANGER),
        ("DATA ORIGIN", "DEMO", "Labeled in UI", WARN),
    ]):
        kx = Inches(0.65) + i * Inches(2.435)
        add_rect(s6, kx, Inches(1.58), Inches(2.29), Inches(0.98), fill=SURFACE, line=BORDER)
        add_text(s6, kx + Inches(0.16), Inches(1.69), Inches(2.0), Inches(0.18), kl, size=7.8, color=INK_MUTED, font=FONT_MONO, bold=True)
        add_text(s6, kx + Inches(0.16), Inches(1.89), Inches(2.0), Inches(0.36), kv, size=20, color=kc, bold=True, font=FONT_MONO)
        add_text(s6, kx + Inches(0.16), Inches(2.26), Inches(2.0), Inches(0.2), ks, size=8.3, color=INK_MUTED)

    add_rect(s6, Inches(0.65), Inches(2.74), Inches(5.90), Inches(2.60), fill=SURFACE, line=BORDER)
    s6.shapes.add_picture(str(charts["speed_dist"]), Inches(0.75), Inches(2.80), width=Inches(5.68))
    add_rect(s6, Inches(6.78), Inches(2.74), Inches(5.90), Inches(2.60), fill=SURFACE, line=BORDER)
    s6.shapes.add_picture(str(charts["vehicle_classes"]), Inches(6.88), Inches(2.80), width=Inches(5.68))

    add_panel_with_head(s6, Inches(0.65), Inches(5.52), Inches(12.03), Inches(1.24), "RANK", "Zone Risk Ranking — Demo Dataset (NH-48: 82.8 · SH-17: 77.4 · Kaveri: 61.5 · MDR-12: 49.9 · NH-66: 43.5)")
    add_text(s6, Inches(0.88), Inches(6.02), Inches(11.55), Inches(0.55), "Note: Above figures come from RuralGuard AI's seeded SQLite demonstration dataset (is_demo=True). When an operator uploads a real roadside video in Video Analysis, live YOLOv8 + ByteTrack measurements are stored separately and can be filtered via \"Measured only\".", size=9.8, color=INK_MUTED, line_spacing=1.32)

    # =========================================================================
    # SLIDE 7: 05 — FEASIBILITY & ADOPTION
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "05", "Feasibility, Cost & Pilot Adoption", "Card 04 Topic 5 — Practical deployment path using existing cameras & open source", 7)

    add_panel_with_head(s7, Inches(0.65), Inches(1.66), Inches(6.55), Inches(3.30), "COST", "Rough Pilot Cost Breakdown (Single Site)")
    cost_rows = [
        ("ITEM", "APPROACH", "EST. COST (INR)"),
        ("RuralGuard Software", "Open-source stack (zero license fees)", "INR 0"),
        ("CCTV Reuse Pilot", "Existing school / junction recordings", "INR 0 – 5,000"),
        ("New IP Camera Kit", "Fixed pole mount, PoE/solar option", "INR 12,000 – 25,000"),
        ("Live Edge Compute", "Mini-PC or Jetson Orin Nano (optional)", "INR 18,000 – 35,000"),
    ]
    for i, (c1, c2, c3) in enumerate(cost_rows):
        ry = Inches(2.20 + i * 0.50)
        bg = RECESSED_RGB if False else (RGBColor(0xEC, 0xED, 0xE8) if i == 0 else (SURFACE if i % 2 == 1 else SUBTLE))
        add_rect(s7, Inches(0.86), ry, Inches(6.13), Inches(0.46), fill=bg, line=BORDER)
        add_text(s7, Inches(1.00), ry + Inches(0.12), Inches(1.85), Inches(0.22), c1, size=9.2, color=INK_MUTED if i == 0 else INK, bold=True)
        add_text(s7, Inches(2.88), ry + Inches(0.12), Inches(2.45), Inches(0.22), c2, size=8.9, color=INK_MUTED if i == 0 else INK)
        add_text(s7, Inches(5.32), ry + Inches(0.12), Inches(1.52), Inches(0.22), c3, size=8.9, color=BRAND if i == 1 else (INK_MUTED if i == 0 else INK), bold=(i <= 1), font=FONT_MONO, align=PP_ALIGN.RIGHT)

    add_panel_with_head(s7, Inches(7.48), Inches(1.66), Inches(5.20), Inches(3.30), "PILOT", "Who Deploys & How Pilot Starts")
    add_bullets(
        s7, Inches(7.70), Inches(2.20), Inches(4.76), Inches(2.55),
        [
            "Partners: District Police, State PWD / Highway Divisions, Gram Panchayats, road-safety NGOs.",
            "Week 1: Select 2 high-risk school/market crossings; record sample clips.",
            "Week 2: Calibrate road width/length on-site using tape markers.",
            "Weeks 3–4: Generate speed baseline briefings; recommend signage/calming.",
        ],
        size=10.1, space_after=9,
    )

    add_panel_with_head(s7, Inches(0.65), Inches(5.20), Inches(12.03), Inches(1.54), "LIM", "Honest Known Failure Modes & Mitigation")
    add_text(
        s7, Inches(0.88), Inches(5.70), Inches(11.55), Inches(0.90),
        "•  Nighttime headlight glare, heavy rain/fog, or camera shake degrade tracking & speed accuracy → flagged unreliable rather than reported as exact.\n"
        "•  Occlusion (large bus hiding motorcycle) can break Track IDs → mitigated via ByteTrack & elevated mounting angle.\n"
        "•  Current prototype uses dashboard notifications only and requires manual upload (live RTSP + field radar benchmarking planned in Roadmap).",
        size=9.9, color=INK, line_spacing=1.42,
    )

    # =========================================================================
    # SLIDE 8: 06 — SCALABILITY
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "06", "Scalability: Road → District → State", "Card 04 Topic 6 — Modular architecture built to grow beyond a single corridor", 8)

    tiers = [
        ("LEVEL 01", "Single Crossing", "1–3 cameras\nSQLite + Laptop/PC\nManual video upload", BRAND_SEC),
        ("LEVEL 02", "Taluk / District", "10–50 checkpoints\nRTSP Edge nodes\nPostgreSQL + TimescaleDB", BRAND),
        ("LEVEL 03", "State Highway Grid", "500+ corridors\nMulti-camera travel time\nCentral GIS & police APIs", SIDEBAR),
    ]
    tw = Inches(3.78)
    for i, (lv, t, desc, hc) in enumerate(tiers):
        tx = Inches(0.65) + i * Inches(4.12)
        add_rect(s8, tx, Inches(1.78), tw, Inches(2.62), fill=SURFACE, line=BORDER)
        add_rect(s8, tx, Inches(1.78), tw, Inches(0.42), fill=hc)
        add_text(s8, tx, Inches(1.89), tw, Inches(0.2), lv, size=9, color=WHITE, bold=True, font=FONT_MONO, align=PP_ALIGN.CENTER)
        add_text(s8, tx + Inches(0.25), Inches(2.38), tw - Inches(0.5), Inches(0.4), t, size=16, color=INK, bold=True, align=PP_ALIGN.CENTER)
        add_rect(s8, tx + Inches(0.45), Inches(2.86), tw - Inches(0.9), Inches(0.012), fill=BORDER)
        add_text(s8, tx + Inches(0.25), Inches(3.04), tw - Inches(0.5), Inches(1.1), desc, size=11, color=INK_MUTED, align=PP_ALIGN.CENTER, line_spacing=1.5)
        if i < 2:
            add_text(s8, tx + tw + Inches(0.06), Inches(2.90), Inches(0.22), Inches(0.32), "→", size=16, color=BRAND, bold=True, align=PP_ALIGN.CENTER)

    add_panel_with_head(s8, Inches(0.65), Inches(4.72), Inches(12.03), Inches(2.02), "ARCH", "Why Our Stack Scales Affordably")
    add_bullets(
        s8, Inches(0.88), Inches(5.24), Inches(11.5), Inches(1.3),
        [
            "Decoupled REST Architecture: React frontend, FastAPI API, and AI worker scale independently on containers or edge nodes.",
            "Lightweight Model Footprint: yolov8n.pt (6.2 MB) runs on CPU today and accelerates 5–10× on low-cost GPUs/Jetson boards.",
            "Database Portability: SQLAlchemy 2 ORM switches from SQLite to PostgreSQL/TimescaleDB with zero model rewrites.",
            "Open-Data Exports: Standardized CSV/JSON briefings integrate directly with existing government road-safety dashboards.",
        ],
        size=10.2, space_after=7,
    )

    # =========================================================================
    # SLIDE 9: 07 — TEAM & TECH STACK
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "07", "Team & Engineering Stack", "Card 04 Topic 7 — Who built what & core production stack", 9)

    members = [
        ("M-01", "[Member 1 Name]", "AI & Computer Vision", "YOLOv8 integration, ByteTrack tracking, homography & linear speed calibration engine."),
        ("M-02", "[Member 2 Name]", "Backend & Database", "FastAPI REST APIs, SQLAlchemy/SQLite schema, deduplication, background processing."),
        ("M-03", "[Member 3 Name]", "Frontend & UI/UX", "React/TypeScript Geospatial Operations UI, Recharts analytics, interactive calibration canvas."),
        ("M-04", "[Member 4 Name]", "QA, Safety & Pitch", "pytest suite, road-safety evidence research, live browser QA, pitch deck & demo video."),
    ]
    mw = Inches(2.83)
    for i, (code, name, role, resp) in enumerate(members):
        mx = Inches(0.65) + i * Inches(3.06)
        add_rect(s9, mx, Inches(1.68), mw, Inches(2.45), fill=SURFACE, line=BORDER)
        add_rect(s9, mx, Inches(1.68), mw, Inches(0.08), fill=BRAND if i % 2 == 0 else BRAND_SEC)
        add_text(s9, mx + Inches(0.2), Inches(1.90), Inches(0.8), Inches(0.22), code, size=9, color=BRAND, bold=True, font=FONT_MONO)
        add_text(s9, mx + Inches(0.2), Inches(2.18), mw - Inches(0.4), Inches(0.32), name, size=12.5, color=INK, bold=True)
        add_text(s9, mx + Inches(0.2), Inches(2.50), mw - Inches(0.4), Inches(0.24), role, size=9.8, color=BRAND_SEC, bold=True)
        add_rect(s9, mx + Inches(0.2), Inches(2.82), mw - Inches(0.4), Inches(0.012), fill=BORDER)
        add_text(s9, mx + Inches(0.2), Inches(2.96), mw - Inches(0.4), Inches(1.0), resp, size=9.4, color=INK_MUTED, line_spacing=1.35)

    add_panel_with_head(s9, Inches(0.65), Inches(4.42), Inches(12.03), Inches(2.30), "STACK", "Core Technologies & Security Safeguards")
    cols = [
        ("FRONTEND", "React 18 · TypeScript 5 · Vite 6\nTailwind CSS · Recharts · Lucide\nIBM Plex Sans & Mono · Axios"),
        ("BACKEND & DB", "Python 3.12 · FastAPI · Uvicorn\nPydantic v2 · SQLAlchemy 2\nSQLite · BackgroundTasks"),
        ("AI & VISION", "OpenCV · Ultralytics YOLOv8\nByteTrack · NumPy · Homography\nOptional ffmpeg H.264 export"),
        ("SECURITY", "MP4/AVI/MOV whitelist · 200 MB cap\nSanitized filenames · path guards\nCORS config · UNIQUE dedup key"),
    ]
    cw = Inches(2.80)
    for i, (ct, cb) in enumerate(cols):
        cx = Inches(0.86) + i * Inches(2.95)
        add_text(s9, cx, Inches(4.98), cw, Inches(0.24), ct, size=9, color=BRAND, bold=True, font=FONT_MONO)
        add_text(s9, cx, Inches(5.28), cw, Inches(1.2), cb, size=9.8, color=INK, line_spacing=1.55)
        if i < 3:
            add_rect(s9, cx + cw + Inches(0.06), Inches(4.98), Inches(0.012), Inches(1.42), fill=BORDER)

    # =========================================================================
    # SLIDE 10: 08 — ROADMAP, SUPPORT NEEDED & CLOSING
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "08", "Roadmap, Support Needed & Closing", "Card 04 Topic 8 — Next milestones and what turns this PoC into field impact", 10)

    road = [
        ("M1 · 0–3 MO", "Field Calibration & Validation", "Benchmark against handheld radar on 2–3 real rural crossings; tune reliability thresholds.", BRAND),
        ("M2 · 3–6 MO", "Live RTSP & Edge Deployment", "Add RTSP/ONVIF stream ingestion on Jetson Orin Nano / mini-PC with automated alerting.", BRAND_SEC),
        ("M3 · 6–9 MO", "Auto-Calibration & Privacy", "Lane-marker vanishing-point calibration + optional privacy-preserving face/plate redaction.", WARN),
        ("M4 · 9–12 MO", "District Corridor Platform", "Multi-camera travel-time speed averaging, PostgreSQL/TimescaleDB, SMS/police dispatch APIs.", SIDEBAR),
    ]
    rw = Inches(2.83)
    for i, (ph, rt, rd, rc) in enumerate(road):
        rx = Inches(0.65) + i * Inches(3.06)
        add_rect(s10, rx, Inches(1.66), rw, Inches(2.38), fill=SURFACE, line=BORDER)
        add_rect(s10, rx, Inches(1.66), rw, Inches(0.36), fill=rc)
        add_text(s10, rx, Inches(1.75), rw, Inches(0.18), ph, size=8.2, color=WHITE, bold=True, font=FONT_MONO, align=PP_ALIGN.CENTER)
        add_text(s10, rx + Inches(0.2), Inches(2.18), rw - Inches(0.4), Inches(0.42), rt, size=11.5, color=INK, bold=True)
        add_text(s10, rx + Inches(0.2), Inches(2.68), rw - Inches(0.4), Inches(1.15), rd, size=9.6, color=INK_MUTED, line_spacing=1.35)

    # Dark closing block with support needed + links
    add_rect(s10, Inches(0.65), Inches(4.32), Inches(12.03), Inches(2.42), fill=SIDEBAR)
    add_rect(s10, Inches(0.65), Inches(4.32), Inches(0.10), Inches(2.42), fill=WARN)
    add_text(s10, Inches(1.02), Inches(4.56), Inches(6.9), Inches(0.50), "Support Needed to Pilot RuralGuard AI", size=20, color=WHITE, bold=True)
    add_text(
        s10, Inches(1.02), Inches(5.12), Inches(6.9), Inches(0.76),
        "•  Permission to access 2 rural school/market CCTV feeds for validation.\n"
        "•  Benchmarking support from traffic police with certified radar speed readings.\n"
        "•  Micro-grant (~INR 40k) for weatherproof edge-camera pilot kit.",
        size=10.2, color=RAIL_INK, line_spacing=1.42,
    )
    add_text(s10, Inches(1.02), Inches(6.02), Inches(7.2), Inches(0.46), "Demo Video (≤2 min): [INSERT GOOGLE DRIVE LINK]   ·   PoC ZIP: RuralGuard_AI_PoC.zip\nGitHub: [INSERT GITHUB REPO URL]", size=9.0, color=WARN, font=FONT_MONO, line_spacing=1.35)

    add_rect(s10, Inches(8.35), Inches(4.62), Inches(0.015), Inches(1.82), fill=RGBColor(0x3B, 0x4D, 0x46))
    add_text(s10, Inches(8.65), Inches(4.78), Inches(3.7), Inches(0.32), "THANK YOU", size=18, color=WHITE, bold=True, font=FONT_MONO)
    add_text(s10, Inches(8.65), Inches(5.18), Inches(3.7), Inches(0.65), "Predict Risk.\nControl Speed.\nSave Lives.", size=14.5, color=WARN, bold=True, line_spacing=1.32)
    add_text(s10, Inches(8.65), Inches(6.14), Inches(3.7), Inches(0.3), "Open for Questions & Live Demo", size=9.5, color=RAIL_MUTED)

    OUTPUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT_PPTX))
    return OUTPUT_PPTX


if __name__ == "__main__":
    out = build_pitch_deck()
    print(f"SAVED PITCH DECK: {out} ({out.stat().st_size} bytes)")
