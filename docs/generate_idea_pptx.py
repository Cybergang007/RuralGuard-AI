"""Generate Card 01: RuralGuard AI Idea Submission PPTX (9 slides mapped 1:1 to Card 01)."""

from __future__ import annotations

import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches

DOCS_DIR = Path(__file__).resolve().parent
if str(DOCS_DIR) not in sys.path:
    sys.path.insert(0, str(DOCS_DIR))

from generate_presentation import (
    BORDER,
    BRAND,
    BRAND_SEC,
    BRAND_TINT,
    DANGER,
    FONT_MONO,
    FONT_SANS,
    INK,
    INK_MUTED,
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
    add_panel_with_head,
    add_rect,
    add_text,
    generate_charts,
    set_slide_bg,
)

OUTPUT_PPTX = Path(__file__).resolve().parents[1] / "submission" / "RuralGuard_AI_Idea_Submission.pptx"


def slide_header(slide, code: str, title: str, subtitle: str, num: int, total: int = 9):
    from generate_presentation import BG_CANVAS
    set_slide_bg(slide, BG_CANVAS)
    add_rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(0.08), fill=BRAND)
    add_text(slide, Inches(0.65), Inches(0.32), Inches(8.0), Inches(0.24), f"CARD 01  ·  POINT {code}  //  RURALGUARD AI", size=9, color=BRAND, bold=True, font=FONT_MONO)
    add_text(slide, Inches(0.65), Inches(0.55), Inches(11.4), Inches(0.45), title, size=23, color=INK, bold=True)
    add_text(slide, Inches(0.65), Inches(1.00), Inches(11.5), Inches(0.28), subtitle, size=11, color=INK_MUTED)
    add_rect(slide, Inches(0.65), Inches(1.34), Inches(12.03), Inches(0.015), fill=BORDER)
    add_rect(slide, Inches(0.65), Inches(7.02), Inches(12.03), Inches(0.012), fill=BORDER)
    add_text(slide, Inches(0.65), Inches(7.09), Inches(9.0), Inches(0.24), "RuralGuard AI  ·  Card 01 Idea Submission  ·  Predict Risk. Control Speed. Save Lives.", size=8.2, color=INK_MUTED, font=FONT_MONO)
    add_text(slide, Inches(11.5), Inches(7.09), Inches(1.18), Inches(0.24), f"{num:02d} / {total:02d}", size=8.2, color=INK_MUTED, font=FONT_MONO, align=PP_ALIGN.RIGHT)


def build_idea_pptx() -> Path:
    charts = generate_charts()
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]

    # SLIDE 1 — Cover
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, SIDEBAR)
    add_rect(s1, Inches(0), Inches(0), Inches(0.16), SLIDE_H, fill=WARN)
    add_rect(s1, Inches(10.1), Inches(0), Inches(3.23), SLIDE_H, fill=SIDEBAR_LIGHT)
    add_rect(s1, Inches(10.1), Inches(0), Inches(0.02), SLIDE_H, fill=RGBColor(0x3B, 0x4D, 0x46))
    for i in range(6):
        add_rect(s1, Inches(11.68), Inches(0.55 + i * 1.15), Inches(0.07), Inches(0.62), fill=WARN)
    add_rect(s1, Inches(10.75), Inches(0.4), Inches(0.03), Inches(6.7), fill=BRAND_SEC)
    add_rect(s1, Inches(12.64), Inches(0.4), Inches(0.03), Inches(6.7), fill=BRAND_SEC)

    add_rect(s1, Inches(0.85), Inches(1.45), Inches(4.55), Inches(0.36), fill=BRAND, line=BRAND_SEC, line_w=0.8)
    add_text(s1, Inches(1.0), Inches(1.53), Inches(4.3), Inches(0.22), "CARD 01  ·  IDEA SUBMISSION (REQUIRED)", size=8.8, color=WHITE, bold=True, font=FONT_MONO)
    add_text(s1, Inches(0.85), Inches(2.15), Inches(8.8), Inches(1.05), "RURALGUARD AI", size=48, color=WHITE, bold=True)
    add_text(s1, Inches(0.85), Inches(3.22), Inches(8.6), Inches(0.62), "AI-Powered Rural Road Speed Monitoring\n& Safety Intelligence Platform", size=20, color=RAIL_INK, line_spacing=1.22)
    add_rect(s1, Inches(0.85), Inches(4.18), Inches(1.8), Inches(0.05), fill=WARN)
    add_text(s1, Inches(0.85), Inches(4.42), Inches(8.2), Inches(0.35), "Covers All 8 Required Card 01 Evaluation Points", size=13.5, color=WARN, bold=True, font=FONT_MONO)
    add_rect(s1, Inches(0.85), Inches(5.85), Inches(8.6), Inches(0.015), fill=RGBColor(0x3B, 0x4D, 0x46))
    for i, (k, v) in enumerate([
        ("THEME", "Safer Speeds on Rural Roads"),
        ("STATUS", "Idea + Working Software PoC"),
        ("TEAM", "[Insert Team Name]"),
    ]):
        mx = Inches(0.85 + i * 2.95)
        add_text(s1, mx, Inches(6.05), Inches(2.75), Inches(0.2), k, size=8, color=RAIL_MUTED, font=FONT_MONO, bold=True)
        add_text(s1, mx, Inches(6.28), Inches(2.75), Inches(0.3), v, size=10.2, color=RAIL_INK)

    # SLIDE 2 — Point 1: Theme
    s2 = prs.slides.add_slide(blank)
    slide_header(s2, "01", "Theme Alignment", "Which hackathon theme RuralGuard AI directly addresses", 2)
    add_panel_with_head(s2, Inches(0.65), Inches(1.90), Inches(12.03), Inches(2.25), "01", "Selected Theme: Safer Speeds on Rural Roads and Highways")
    add_rect(s2, Inches(0.65), Inches(1.90), Inches(0.10), Inches(2.25), fill=BRAND)
    add_text(
        s2, Inches(1.00), Inches(2.58), Inches(11.35), Inches(1.25),
        "RuralGuard AI directly addresses Safer Speeds on Rural Roads and Highways by turning standard roadside video footage into calibrated vehicle speed estimates, location-specific violation logs, and transparent risk-zone rankings — giving rural highway authorities and traffic police continuous visibility without costly radar hardware.",
        size=15, color=INK, line_spacing=1.42,
    )
    for i, (lbl, desc) in enumerate([
        ("CONTINUOUS", "Replaces brief manual speed checks with repeatable video analysis."),
        ("AFFORDABLE", "Open-source software runs on existing CCTV or low-cost IP cameras."),
        ("ACTIONABLE", "Identifies exact zones and peak hours needing calming interventions."),
    ]):
        bx = Inches(0.65 + i * 4.09)
        add_rect(s2, bx, Inches(4.52), Inches(3.84), Inches(1.75), fill=SURFACE, line=BORDER)
        add_rect(s2, bx, Inches(4.52), Inches(3.84), Inches(0.08), fill=BRAND_SEC)
        add_text(s2, bx + Inches(0.24), Inches(4.84), Inches(3.36), Inches(0.30), lbl, size=11, color=BRAND, bold=True, font=FONT_MONO)
        add_text(s2, bx + Inches(0.24), Inches(5.22), Inches(3.36), Inches(0.80), desc, size=12, color=INK, line_spacing=1.35)

    # SLIDE 3 — Point 2: Problem Definition
    s3 = prs.slides.add_slide(blank)
    slide_header(s3, "02", "Problem Definition", "The exact rural road safety problem in three sentences", 3)
    add_rect(s3, Inches(0.65), Inches(2.05), Inches(12.03), Inches(2.85), fill=SURFACE, line=BORDER)
    add_rect(s3, Inches(0.65), Inches(2.05), Inches(0.12), Inches(2.85), fill=DANGER)
    add_text(
        s3, Inches(1.10), Inches(2.55), Inches(11.15), Inches(1.95),
        "1.  Rural roads and highways experience persistent, dangerous speeding near schools, village markets, blind bends, and unlit crossings where enforcement is sporadic or absent.\n\n"
        "2.  Traditional radar guns and manual checks capture only brief snapshots and produce no location-based speed analytics to guide signage, speed-calming works, or patrol allocation.\n\n"
        "3.  As a result, preventable high-speed collisions continue to cause disproportionate fatalities and severe injuries on under-monitored non-urban road networks.",
        size=14.2, color=INK, line_spacing=1.35,
    )
    add_rect(s3, Inches(0.65), Inches(5.25), Inches(12.03), Inches(1.05), fill=WARN_TINT, line=RGBColor(0xEB, 0xD3, 0xAA))
    add_text(s3, Inches(0.95), Inches(5.58), Inches(11.4), Inches(0.45), "KEY GAP:   Existing enforcement focuses on urban junctions and expressways, leaving district and village corridors blind to continuous speed risk.", size=12.5, color=INK, bold=True)

    # SLIDE 4 — Point 3: Road Users and Place
    s4 = prs.slides.add_slide(blank)
    slide_header(s4, "03", "Road Users and Place", "Who gets hurt, where it happens, and when risk peaks", 4)
    for i, (tag, title, col, items) in enumerate([
        ("WHO", "Vulnerable Road Users", DANGER, [
            "Schoolchildren & elderly pedestrians crossing rural roads daily.",
            "Local market-goers walking along shoulder-less verges.",
            "Powered two-wheeler riders & cyclists sharing narrow lanes.",
            "Slow agricultural & tractor operators exposed to fast overtaking.",
        ]),
        ("WHERE", "High-Risk Locations", WARN, [
            "Village school crossings on National & State Highways.",
            "Uncontrolled local market intersections with mixed turns.",
            "Poorly illuminated blind curves and bends.",
            "Narrow single-carriageway bridge approaches.",
        ]),
        ("WHEN", "Peak Danger Windows", BRAND, [
            "Morning & afternoon school opening / dismissal hours.",
            "Weekly haat / daily market commuting surges.",
            "Nighttime low-visibility hours with headlight glare.",
            "Off-peak highway hours when through-traffic accelerates.",
        ]),
    ]):
        cx = Inches(0.65 + i * 4.09)
        add_panel_with_head(s4, cx, Inches(1.88), Inches(3.84), Inches(4.55), tag, title)
        add_rect(s4, cx, Inches(1.88), Inches(3.84), Inches(0.08), fill=col)
        add_bullets(s4, cx + Inches(0.24), Inches(2.54), Inches(3.36), Inches(3.6), items, size=12, space_after=16)

    # SLIDE 5 — Point 4: Proposed Solution
    s5 = prs.slides.add_slide(blank)
    slide_header(s5, "04", "Proposed Solution", "What RuralGuard AI does — a working software decision-support platform", 5)
    add_panel_with_head(s5, Inches(0.65), Inches(1.66), Inches(6.0), Inches(4.95), "SOL", "Core Capabilities")
    add_bullets(
        s5, Inches(0.90), Inches(2.26), Inches(5.5), Inches(4.0),
        [
            "Video Ingestion: accepts MP4/AVI/MOV clips from roadside CCTV with validation and safe storage.",
            "AI Vehicle Detection & Tracking: YOLOv8 detects cars, motorcycles, buses, and trucks; ByteTrack assigns persistent Track IDs.",
            "Calibrated Speed Estimation: converts pixel displacement to km/h using 2-point linear scale or 4-point perspective homography.",
            "Deduplicated Violation Engine: compares speeds to configurable zone limits, prevents duplicates, saves evidence snapshots, and alerts operators.",
            "Transparent Risk Scoring: ranks rural zones on a 0–100 index and exports CSV/JSON/printable briefings.",
        ],
        size=11.5, space_after=14,
    )
    add_panel_with_head(s5, Inches(6.92), Inches(1.66), Inches(5.76), Inches(3.15), "FIG", "Perspective-Aware Speed Estimation")
    s5.shapes.add_picture(str(charts["homography"]), Inches(7.08), Inches(2.14), width=Inches(5.44))
    add_panel_with_head(s5, Inches(6.92), Inches(5.02), Inches(5.76), Inches(1.59), "SCOPE", "Honest Decision-Support Scope")
    add_text(
        s5, Inches(7.14), Inches(5.52), Inches(5.32), Inches(0.95),
        "RuralGuard AI supports safety planning and patrol targeting. It does not directly control vehicles or replace certified radar/lidar devices. Field validation is required prior to enforcement deployment.",
        size=10.5, color=INK_MUTED, line_spacing=1.35,
    )

    # SLIDE 6 — Point 5: Novelty
    s6 = prs.slides.add_slide(blank)
    slide_header(s6, "05", "Novelty", "What is new in RuralGuard AI compared with existing approaches", 6)
    for i, (code, title, desc, col) in enumerate([
        ("N-01", "Interactive 4-Point Road Homography", "Eliminates universal pixel-to-meter errors on angled cameras — operators click 4 corners of a known road patch right inside the browser.", BRAND),
        ("N-02", "Reliability Guardrails & Honest AI", "Flags noisy/short/erratic tracks as unreliable instead of guessing, and never silently substitutes mock detections when YOLO fails to load.", DANGER),
        ("N-03", "Zero-Fabrication Risk Scoring", "Excludes missing accident history instead of inventing crash counts, automatically renormalizing transparent weights across live indicators.", WARN),
        ("N-04", "Explicit Provenance (DEMO vs AI)", "Every record carries an is_demo flag so judges and officials always see measured video detections cleanly separated from demo records.", BRAND_SEC),
    ]):
        ci, ri = i % 2, i // 2
        px, py = Inches(0.65 + ci * 6.18), Inches(1.78 + ri * 2.40)
        add_panel_with_head(s6, px, py, Inches(5.85), Inches(2.12), code, title)
        add_rect(s6, px, py, Inches(0.10), Inches(2.12), fill=col)
        add_text(s6, px + Inches(0.28), py + Inches(0.62), Inches(5.32), Inches(1.25), desc, size=12.4, color=INK, line_spacing=1.42)

    # SLIDE 7 — Point 6: Road Safety Impact
    s7 = prs.slides.add_slide(blank)
    slide_header(s7, "06", "Road Safety Impact", "Target outcome and how impact is measured quantitatively", 7)
    add_panel_with_head(s7, Inches(0.65), Inches(1.68), Inches(5.85), Inches(4.85), "KPI", "Target Outcome & Metrics")
    add_bullets(
        s7, Inches(0.90), Inches(2.28), Inches(5.35), Inches(3.9),
        [
            "Target Outcome: Lower high-speed vehicle exposure at vulnerable village crossings through data-driven calming works and patrols.",
            "Before/After Speeds: Track mean & 85th-percentile estimated speed (km/h) pre- and post-intervention.",
            "Violation Rate (%): Monitor share of tracked vehicles exceeding zone limits and critical (≥ +25 km/h) counts.",
            "Peak Risk Windows: Use 24-hour profiles to align enforcement with school and market rush hours.",
            "Prioritization Index: Compare zone risk scores (0–100) to spend limited rural road-safety budgets effectively.",
        ],
        size=11.5, space_after=14,
    )
    add_panel_with_head(s7, Inches(6.78), Inches(1.68), Inches(5.90), Inches(4.85), "RSK", "Transparent Risk Index Weighting")
    s7.shapes.add_picture(str(charts["risk_weights"]), Inches(6.95), Inches(2.28), width=Inches(5.55))
    add_text(
        s7, Inches(7.02), Inches(5.45), Inches(5.42), Inches(0.85),
        "Every factor contributes visible points to the zone score. When verified historical incident counts are omitted, weights renormalize cleanly across the remaining 4 monitoring factors.",
        size=10.3, color=INK_MUTED, line_spacing=1.35,
    )

    # SLIDE 8 — Point 7: Evidence
    s8 = prs.slides.add_slide(blank)
    slide_header(s8, "07", "Evidence of Harm", "Verified public road-safety statistics from MoRTH 2023 & WHO 2023", 8)
    stats = [
        ("68.1%", "Over-speeding share of road crash deaths in India (2023)", "MoRTH, Road Accidents in India 2023", DANGER),
        ("40.7%", "70,339 fatalities on 'Other Roads' (rural, district & local)", "MoRTH 2023 · 46.8% of 4,80,583 crashes", WARN),
        ("1.19M", "Annual global road crash deaths (leading killer ages 5–29)", "WHO Global Status Report 2023", BRAND),
        ("53%", "Share of global deaths among vulnerable road users", "23% pedestrians · 21% 2/3-wheelers (WHO)", BRAND_SEC),
    ]
    for i, (num, desc, src, col) in enumerate(stats):
        ci, ri = i % 2, i // 2
        sx, sy = Inches(0.65 + ci * 6.18), Inches(1.78 + ri * 1.98)
        add_rect(s8, sx, sy, Inches(5.85), Inches(1.70), fill=SURFACE, line=BORDER)
        add_rect(s8, sx, sy, Inches(0.10), Inches(1.70), fill=col)
        add_text(s8, sx + Inches(0.30), sy + Inches(0.24), Inches(2.2), Inches(0.70), num, size=34, color=col, bold=True, font=FONT_MONO)
        add_text(s8, sx + Inches(2.45), sy + Inches(0.34), Inches(3.2), Inches(0.72), desc, size=11.2, color=INK, bold=True, line_spacing=1.3)
        add_text(s8, sx + Inches(0.30), sy + Inches(1.22), Inches(5.3), Inches(0.26), src, size=8.8, color=INK_MUTED, font=FONT_MONO)

    add_rect(s8, Inches(0.65), Inches(5.82), Inches(12.03), Inches(0.84), fill=BRAND_TINT, line=RGBColor(0xC2, 0xD1, 0xC8))
    add_text(
        s8, Inches(0.95), Inches(6.02), Inches(11.45), Inches(0.46),
        "WHO Global Status Report 2023 also finds 80% of roads worldwide lack pedestrian sidewalks or safety regulations. [Optional: add local corridor field observation photo or speed-survey count here.]",
        size=10.6, color=INK, line_spacing=1.32,
    )

    # SLIDE 9 — Point 8: Feasibility & Cost
    s9 = prs.slides.add_slide(blank)
    slide_header(s9, "08", "Feasibility, Deployment & Cost", "Who deploys RuralGuard AI and rough pilot cost estimate", 9)
    add_panel_with_head(s9, Inches(0.65), Inches(1.68), Inches(6.70), Inches(3.38), "COST", "Rough Pilot Cost Breakdown (Single Site)")
    rows = [
        ("COMPONENT", "PILOT APPROACH", "EST. COST (INR)"),
        ("Software Platform", "Open-source FastAPI, YOLOv8n, ByteTrack, React", "INR 0"),
        ("CCTV Reuse Pilot", "Existing school / junction video recordings", "INR 0 – 5,000"),
        ("New IP Camera Kit", "Fixed pole mount + PoE / solar option", "INR 12,000 – 25,000"),
        ("Edge Compute (opt.)", "Mini-PC or Jetson Orin Nano for live RTSP", "INR 18,000 – 35,000"),
    ]
    for i, (c1, c2, c3) in enumerate(rows):
        ry = Inches(2.22 + i * 0.52)
        bg = RGBColor(0xEC, 0xED, 0xE8) if i == 0 else (SURFACE if i % 2 == 1 else SUBTLE)
        add_rect(s9, Inches(0.86), ry, Inches(6.28), Inches(0.48), fill=bg, line=BORDER)
        add_text(s9, Inches(1.00), ry + Inches(0.13), Inches(1.90), Inches(0.22), c1, size=9.2, color=INK_MUTED if i == 0 else INK, bold=True)
        add_text(s9, Inches(2.92), ry + Inches(0.13), Inches(2.65), Inches(0.22), c2, size=8.9, color=INK_MUTED if i == 0 else INK)
        add_text(s9, Inches(5.55), ry + Inches(0.13), Inches(1.45), Inches(0.22), c3, size=8.8, color=BRAND if i == 1 else (INK_MUTED if i == 0 else INK), bold=(i <= 1), font=FONT_MONO, align=PP_ALIGN.RIGHT)

    add_panel_with_head(s9, Inches(7.62), Inches(1.68), Inches(5.06), Inches(3.38), "DEPLOY", "Who Deploys It")
    add_bullets(
        s9, Inches(7.86), Inches(2.24), Inches(4.60), Inches(2.60),
        [
            "District Highway Authorities (PWD / NHAI / SH).",
            "Rural Traffic Police patrol & enforcement units.",
            "Gram Panchayat road-safety committees.",
            "Academic & NGO road safety audit teams.",
        ],
        size=11.0, space_after=13,
    )

    add_rect(s9, Inches(0.65), Inches(5.32), Inches(12.03), Inches(1.38), fill=SIDEBAR)
    add_rect(s9, Inches(0.65), Inches(5.32), Inches(0.10), Inches(1.38), fill=WARN)
    add_text(s9, Inches(1.00), Inches(5.54), Inches(11.3), Inches(0.32), "Working PoC Ready  ·  13/13 Tests Passed  ·  Live YOLOv8n + ByteTrack Verified", size=14.5, color=WHITE, bold=True)
    add_text(s9, Inches(1.00), Inches(5.96), Inches(11.3), Inches(0.50), "Team: [Member 1 — AI/CV]  ·  [Member 2 — Backend]  ·  [Member 3 — Frontend]  ·  [Member 4 — QA/Research]\nPitch Deck: RuralGuard_AI_Pitch_Deck.pptx   ·   PoC ZIP: RuralGuard_AI_PoC.zip   ·   Demo Video: [INSERT DRIVE LINK]", size=9.8, color=RAIL_INK, line_spacing=1.42)

    OUTPUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT_PPTX))
    return OUTPUT_PPTX


if __name__ == "__main__":
    out = build_idea_pptx()
    print(f"SAVED IDEA PPTX: {out} ({out.stat().st_size} bytes)")
