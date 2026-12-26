"""Generate the 10-slide RuralGuard AI hackathon presentation (.pptx)."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ---------------------------------------------------------------------------
# Brand Palette — Geospatial Intelligence + Transportation Operations
# ---------------------------------------------------------------------------
BG_CANVAS = RGBColor(0xF4, 0xF5, 0xF1)      # #F4F5F1
SURFACE = RGBColor(0xFF, 0xFF, 0xFF)        # #FFFFFF
SUBTLE = RGBColor(0xF8, 0xF9, 0xF6)         # #F8F9F6
RECESSED = RGBColor(0xEC, 0xED, 0xE8)       # #ECEDE8
SIDEBAR = RGBColor(0x20, 0x2B, 0x27)        # #202B27
SIDEBAR_LIGHT = RGBColor(0x2C, 0x3A, 0x35)  # #2C3A35
BRAND = RGBColor(0x31, 0x5B, 0x48)          # #315B48
BRAND_SEC = RGBColor(0x53, 0x77, 0x65)      # #537765
BRAND_TINT = RGBColor(0xEB, 0xF1, 0xED)     # #EBF1ED
INK = RGBColor(0x25, 0x2C, 0x28)            # #252C28
INK_MUTED = RGBColor(0x73, 0x7D, 0x76)      # #737D76
BORDER = RGBColor(0xDF, 0xE3, 0xDD)         # #DFE3DD
WARN = RGBColor(0xD6, 0x9B, 0x42)           # #D69B42
WARN_TINT = RGBColor(0xFB, 0xF4, 0xE7)      # #FBF4E7
DANGER = RGBColor(0xB9, 0x4C, 0x46)         # #B94C46
DANGER_TINT = RGBColor(0xF9, 0xEC, 0xEB)    # #F9ECEB
SUCCESS = RGBColor(0x43, 0x82, 0x67)        # #438267
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RAIL_INK = RGBColor(0xE7, 0xEB, 0xE8)
RAIL_MUTED = RGBColor(0x9D, 0xAB, 0xA4)

FONT_SANS = "IBM Plex Sans"
FONT_MONO = "IBM Plex Mono"

ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = ROOT / "docs" / "ppt_assets"
OUTPUT_PATH = ROOT / "docs" / "RuralGuard_AI_Presentation.pptx"
OVERVIEW_SHOT = Path(
    r"C:\Users\RITHIK R\.gemini\antigravity\brain\2640847b-f3d9-4a35-b1bd-f48af4d2bafc\browser_evidence\10008619-baac-4006-badc-692bc2fc47e6\final_step_54.png"
)

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def generate_charts() -> dict[str, Path]:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#C9CFC6"
    plt.rcParams["axes.linewidth"] = 0.8

    paths: dict[str, Path] = {}

    # 1. Speed Distribution chart (from live SQLite DEMO DATA)
    fig, ax = plt.subplots(figsize=(5.4, 2.9), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    labels = ["0-30", "31-45", "46-60", "61-75", "76-90", "90+"]
    counts = [17, 64, 40, 19, 11, 2]
    colors = ["#537765", "#537765", "#D69B42", "#B94C46", "#B94C46", "#B94C46"]
    bars = ax.bar(labels, counts, color=colors, width=0.62, zorder=3)
    for bar, cnt in zip(bars, counts):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            cnt + 1.8,
            str(cnt),
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color="#252C28",
        )
    ax.set_title("Speed Distribution (km/h) — DEMO DATA", fontsize=10, fontweight="bold", color="#252C28", pad=10, loc="left")
    ax.set_ylabel("Vehicles", fontsize=8.5, color="#737D76")
    ax.set_ylim(0, 76)
    ax.grid(axis="y", color="#E6E9E3", linestyle="--", linewidth=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(axis="both", labelsize=8.5, colors="#4E5751")
    plt.tight_layout()
    p_speed = ASSETS_DIR / "speed_dist.png"
    plt.savefig(p_speed, facecolor="#FFFFFF", dpi=200)
    plt.close(fig)
    paths["speed_dist"] = p_speed

    # 2. Vehicle Classification chart (from live SQLite DEMO DATA)
    fig, ax = plt.subplots(figsize=(5.4, 2.9), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    cls_labels = ["Car", "Motorcycle", "Truck", "Bus"]
    cls_counts = [66, 46, 23, 18]
    cls_colors = ["#315B48", "#537765", "#737D76", "#D69B42"]
    y_pos = np.arange(len(cls_labels))
    bars = ax.barh(y_pos, cls_counts, color=cls_colors, height=0.58, zorder=3)
    ax.invert_yaxis()
    for bar, cnt in zip(bars, cls_counts):
        pct = cnt / 153 * 100
        ax.text(
            cnt + 1.5,
            bar.get_y() + bar.get_height() / 2,
            f"{cnt}  ({pct:.1f}%)",
            va="center",
            ha="left",
            fontsize=8.5,
            fontweight="bold",
            color="#252C28",
        )
    ax.set_yticks(y_pos)
    ax.set_yticklabels(cls_labels, fontsize=9, color="#252C28", fontweight="medium")
    ax.set_xlim(0, 88)
    ax.set_title("Vehicle Classification (n=153) — DEMO DATA", fontsize=10, fontweight="bold", color="#252C28", pad=10, loc="left")
    ax.grid(axis="x", color="#E6E9E3", linestyle="--", linewidth=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(axis="x", labelsize=8.5, colors="#4E5751")
    plt.tight_layout()
    p_cls = ASSETS_DIR / "vehicle_classes.png"
    plt.savefig(p_cls, facecolor="#FFFFFF", dpi=200)
    plt.close(fig)
    paths["vehicle_classes"] = p_cls

    # 3. Transparent Risk Factor Weights horizontal bar
    fig, ax = plt.subplots(figsize=(5.5, 2.95), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    factors = [
        "Speeding Frequency",
        "Violation Volume\n(+Critical Weight)",
        "Traffic Volume",
        "Pedestrian Activity",
        "Historical Incidents\n(Optional / Supplied)",
    ]
    weights = [35, 25, 15, 15, 10]
    w_colors = ["#B94C46", "#D69B42", "#537765", "#315B48", "#737D76"]
    yp = np.arange(len(factors))
    bars = ax.barh(yp, weights, color=w_colors, height=0.58, zorder=3)
    ax.invert_yaxis()
    for bar, w in zip(bars, weights):
        ax.text(w + 0.9, bar.get_y() + bar.get_height() / 2, f"{w}%", va="center", fontsize=8.5, fontweight="bold", color="#252C28")
    ax.set_yticks(yp)
    ax.set_yticklabels(factors, fontsize=8.2, color="#252C28")
    ax.set_xlim(0, 44)
    ax.set_title("Transparent Risk Index Weighting (0–100 Scale)", fontsize=9.8, fontweight="bold", color="#252C28", pad=10, loc="left")
    ax.grid(axis="x", color="#E6E9E3", linestyle="--", linewidth=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(axis="x", labelsize=8, colors="#737D76")
    plt.tight_layout()
    p_risk = ASSETS_DIR / "risk_weights.png"
    plt.savefig(p_risk, facecolor="#FFFFFF", dpi=200)
    plt.close(fig)
    paths["risk_weights"] = p_risk

    # 4. Homography perspective calibration schematic
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(5.8, 2.75), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")

    # Left: Camera perspective view
    ax1.set_facecolor("#171E1B")
    trap = np.array([[0.30, 0.72], [0.70, 0.72], [0.92, 0.14], [0.08, 0.14], [0.30, 0.72]])
    ax1.fill(trap[:-1, 0], trap[:-1, 1], color="#D69B42", alpha=0.22)
    ax1.plot(trap[:, 0], trap[:, 1], color="#D69B42", linewidth=1.8)
    for idx, (x, y) in enumerate(trap[:-1]):
        ax1.scatter([x], [y], color="#D69B42", s=34, zorder=5)
        ax1.text(x + 0.03, y + 0.04, f"P{idx+1}", color="#FFFFFF", fontsize=7.5, fontweight="bold")
    ax1.plot([0.5, 0.5], [0.18, 0.68], color="#E7EBE8", linestyle="--", linewidth=1.0, alpha=0.7)
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1)
    ax1.set_xticks([])
    ax1.set_yticks([])
    ax1.set_title("Camera Frame (Pixels)", fontsize=8.5, fontweight="bold", color="#252C28", pad=6)

    # Right: Rectified bird's-eye world plane
    ax2.set_facecolor("#EBF1ED")
    rect = np.array([[0.18, 0.14], [0.82, 0.14], [0.82, 0.86], [0.18, 0.86], [0.18, 0.14]])
    ax2.fill(rect[:-1, 0], rect[:-1, 1], color="#315B48", alpha=0.14)
    ax2.plot(rect[:, 0], rect[:, 1], color="#315B48", linewidth=1.8)
    ax2.annotate("", xy=(0.82, 0.07), xytext=(0.18, 0.07), arrowprops=dict(arrowstyle="<->", color="#315B48", lw=1.2))
    ax2.text(0.5, 0.015, "Width (e.g., 7.5 m)", ha="center", fontsize=7, color="#315B48", fontweight="bold")
    ax2.annotate("", xy=(0.90, 0.86), xytext=(0.90, 0.14), arrowprops=dict(arrowstyle="<->", color="#315B48", lw=1.2))
    ax2.text(0.955, 0.5, "Length\n(30 m)", ha="center", va="center", fontsize=7, color="#315B48", fontweight="bold", rotation=90)
    # Vehicle movement arrow
    ax2.scatter([0.5, 0.5], [0.28, 0.72], color="#B94C46", s=30, zorder=5)
    ax2.annotate("", xy=(0.5, 0.70), xytext=(0.5, 0.30), arrowprops=dict(arrowstyle="->", color="#B94C46", lw=1.6))
    ax2.text(0.45, 0.50, "Δd (m)\nΔt (s)", ha="right", va="center", fontsize=7, color="#B94C46", fontweight="bold")
    ax2.set_xlim(0, 1.05)
    ax2.set_ylim(-0.02, 0.96)
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.set_title("Road Plane (Meters via Homography)", fontsize=8.5, fontweight="bold", color="#252C28", pad=6)

    plt.tight_layout(w_pad=1.6)
    p_hom = ASSETS_DIR / "homography_diagram.png"
    plt.savefig(p_hom, facecolor="#FFFFFF", dpi=200)
    plt.close(fig)
    paths["homography"] = p_hom

    return paths


# ---------------------------------------------------------------------------
# Slide Helper Utilities
# ---------------------------------------------------------------------------
def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill=None, line=None, line_w=0.75, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, x, y, w, h)
    if rounded:
        shp.adjustments[0] = 0.04
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    return shp


def add_text(slide, x, y, w, h, text, size=12, color=INK, bold=False, font=FONT_SANS, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.2):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Pt(0)
    tf.margin_right = Pt(0)
    tf.margin_top = Pt(0)
    tf.margin_bottom = Pt(0)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items: list[str], size=11.5, color=INK, space_after=6, bullet="▪  "):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(0)
    tf.margin_right = Pt(0)
    tf.margin_top = Pt(0)
    tf.margin_bottom = Pt(0)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.22
        r_b = p.add_run()
        r_b.text = bullet
        r_b.font.name = FONT_MONO
        r_b.font.size = Pt(size - 0.5)
        r_b.font.color.rgb = BRAND
        r_t = p.add_run()
        r_t.text = item
        r_t.font.name = FONT_SANS
        r_t.font.size = Pt(size)
        r_t.font.color.rgb = color
    return tb


def add_header(slide, index: str, title: str, subtitle: str, slide_num: int):
    set_slide_bg(slide, BG_CANVAS)
    # Thin top forest bar
    add_rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(0.08), fill=BRAND)
    # Index & title
    add_text(slide, Inches(0.65), Inches(0.32), Inches(6), Inches(0.24), f"{index} // RURALGUARD AI", size=9, color=BRAND, bold=True, font=FONT_MONO)
    add_text(slide, Inches(0.65), Inches(0.55), Inches(10.8), Inches(0.45), title, size=23, color=INK, bold=True)
    add_text(slide, Inches(0.65), Inches(1.00), Inches(11.5), Inches(0.28), subtitle, size=11, color=INK_MUTED)
    add_rect(slide, Inches(0.65), Inches(1.34), Inches(12.03), Inches(0.015), fill=BORDER)
    # Footer
    add_rect(slide, Inches(0.65), Inches(7.02), Inches(12.03), Inches(0.012), fill=BORDER)
    add_text(slide, Inches(0.65), Inches(7.09), Inches(8.5), Inches(0.24), "RuralGuard AI  ·  Predict Risk. Control Speed. Save Lives.  ·  Decision-Support Prototype", size=8.2, color=INK_MUTED, font=FONT_MONO)
    add_text(slide, Inches(11.5), Inches(7.09), Inches(1.18), Inches(0.24), f"{slide_num:02d} / 10", size=8.2, color=INK_MUTED, font=FONT_MONO, align=PP_ALIGN.RIGHT)


def add_panel_with_head(slide, x, y, w, h, code: str, heading: str):
    add_rect(slide, x, y, w, h, fill=SURFACE, line=BORDER, line_w=0.8)
    add_rect(slide, x, y, w, Inches(0.38), fill=SUBTLE, line=BORDER, line_w=0.7)
    add_text(slide, x + Inches(0.16), y + Inches(0.10), Inches(0.55), Inches(0.2), code, size=8.5, color=BRAND, bold=True, font=FONT_MONO)
    add_text(slide, x + Inches(0.60), y + Inches(0.09), w - Inches(0.75), Inches(0.22), heading, size=10.5, color=INK, bold=True)


def build_deck() -> Path:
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
    # Left architectural accent strip
    add_rect(s1, Inches(0), Inches(0), Inches(0.16), SLIDE_H, fill=WARN)
    # Subtle corridor lane lines on right side (geometric identity)
    add_rect(s1, Inches(10.1), Inches(0), Inches(3.23), SLIDE_H, fill=SIDEBAR_LIGHT)
    add_rect(s1, Inches(10.1), Inches(0), Inches(0.02), SLIDE_H, fill=RGBColor(0x3B, 0x4D, 0x46))
    for i in range(6):
        add_rect(s1, Inches(11.68), Inches(0.55 + i * 1.15), Inches(0.07), Inches(0.62), fill=WARN)
    add_rect(s1, Inches(10.75), Inches(0.4), Inches(0.03), Inches(6.7), fill=RGBColor(0x53, 0x77, 0x65))
    add_rect(s1, Inches(12.64), Inches(0.4), Inches(0.03), Inches(6.7), fill=RGBColor(0x53, 0x77, 0x65))

    # Theme badge
    add_rect(s1, Inches(0.85), Inches(1.45), Inches(4.15), Inches(0.36), fill=BRAND, line=BRAND_SEC, line_w=0.8)
    add_text(s1, Inches(1.0), Inches(1.53), Inches(3.9), Inches(0.22), "CHALLENGE: SAFER SPEEDS ON RURAL ROADS", size=8.8, color=WHITE, bold=True, font=FONT_MONO)

    add_text(s1, Inches(0.85), Inches(2.15), Inches(8.8), Inches(1.05), "RURALGUARD AI", size=48, color=WHITE, bold=True)
    add_text(s1, Inches(0.85), Inches(3.22), Inches(8.6), Inches(0.6), "AI-Powered Rural Road Speed Monitoring\n& Safety Intelligence Platform", size=20, color=RAIL_INK, line_spacing=1.22)
    add_rect(s1, Inches(0.85), Inches(4.18), Inches(1.8), Inches(0.05), fill=WARN)
    add_text(s1, Inches(0.85), Inches(4.42), Inches(8.2), Inches(0.35), "Predict Risk. Control Speed. Save Lives.", size=14.5, color=WARN, bold=True, font=FONT_MONO)

    # Bottom metadata row
    add_rect(s1, Inches(0.85), Inches(5.85), Inches(8.6), Inches(0.015), fill=RGBColor(0x3B, 0x4D, 0x46))
    meta = [
        ("PLATFORM", "FastAPI · YOLOv8 · ByteTrack · React"),
        ("TYPE", "Decision-Support Prototype"),
        ("TEAM", "[Insert Team Name]"),
    ]
    for i, (k, v) in enumerate(meta):
        mx = Inches(0.85 + i * 2.95)
        add_text(s1, mx, Inches(6.05), Inches(2.75), Inches(0.2), k, size=8, color=RAIL_MUTED, font=FONT_MONO, bold=True)
        add_text(s1, mx, Inches(6.28), Inches(2.75), Inches(0.3), v, size=10.2, color=RAIL_INK)

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "01", "Problem Statement", "Why rural roads require continuous, location-aware speed monitoring", 2)

    add_panel_with_head(s2, Inches(0.65), Inches(1.62), Inches(6.3), Inches(3.6), "P-01", "High-Risk Rural Road Realities")
    add_bullets(
        s2, Inches(0.88), Inches(2.22), Inches(5.85), Inches(2.75),
        [
            "Dangerous speeding persists near village school crossings, local markets, pedestrian zones, and sharp unlit bends.",
            "Mixed rural traffic (cars, motorcycles, buses, heavy trucks) creates severe speed differentials at bridge approaches and junctions.",
            "Manual checks and sporadic enforcement cannot provide continuous 24/7 monitoring across dispersed rural corridors.",
            "Authorities lack location-based speed analytics to prioritize signage, speed-calming works, and patrol deployment.",
        ],
        size=11.5, space_after=11,
    )

    # Right column: 4 high-risk zone tiles
    zones_info = [
        ("SCHOOL ZONES", "High pedestrian crossing peaks during opening/dismissal hours", DANGER),
        ("MARKET JUNCTIONS", "Uncontrolled rural intersections with mixed turning traffic", DANGER),
        ("BLIND CURVES", "Limited sight distance and poor nighttime illumination", WARN),
        ("BRIDGE APPROACHES", "Heavy freight merging with slow agricultural vehicles", BRAND_SEC),
    ]
    for i, (zt, zd, stripe) in enumerate(zones_info):
        zy = Inches(1.62 + i * 0.92)
        add_rect(s2, Inches(7.2), zy, Inches(5.48), Inches(0.80), fill=SURFACE, line=BORDER)
        add_rect(s2, Inches(7.2), zy, Inches(0.08), Inches(0.80), fill=stripe)
        add_text(s2, Inches(7.45), zy + Inches(0.14), Inches(5.0), Inches(0.22), zt, size=9.5, color=INK, bold=True, font=FONT_MONO)
        add_text(s2, Inches(7.45), zy + Inches(0.39), Inches(5.0), Inches(0.32), zd, size=10.5, color=INK_MUTED)

    # Bottom contrast bar: Traditional vs RuralGuard AI
    add_rect(s2, Inches(0.65), Inches(5.52), Inches(12.03), Inches(1.18), fill=SUBTLE, line=BORDER)
    add_rect(s2, Inches(0.65), Inches(5.52), Inches(0.08), Inches(1.18), fill=BRAND)
    add_text(s2, Inches(0.95), Inches(5.68), Inches(11.4), Inches(0.25), "GAP WE ADDRESS  //  FROM EPISODIC OBSERVATION TO CONTINUOUS INTELLIGENCE", size=9, color=BRAND, bold=True, font=FONT_MONO)
    add_text(
        s2, Inches(0.95), Inches(5.98), Inches(11.4), Inches(0.55),
        "Primary users: Traffic Police  ·  Highway Authorities  ·  Road Safety Administrators  ·  Rural Infrastructure Teams\n"
        "Goal: Convert existing road video footage into calibrated speed insights, deduplicated violation logs, and transparent risk-zone rankings.",
        size=11.2, color=INK, line_spacing=1.35,
    )

    # =========================================================================
    # SLIDE 3: PROPOSED SOLUTION
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "02", "Proposed Solution: RuralGuard AI", "End-to-end AI road safety decision-support platform", 3)

    pillars = [
        ("01", "Detect & Track", BRAND, [
            "Processes uploaded MP4, AVI & MOV road clips using OpenCV.",
            "Ultralytics YOLOv8 detects cars, motorcycles, buses, and trucks.",
            "ByteTrack assigns persistent integer tracking IDs across frames.",
            "Renders annotated video output with bounding boxes & trails.",
        ]),
        ("02", "Calibrate & Estimate", BRAND_SEC, [
            "Never interprets raw pixels directly as real-world meters.",
            "Supports 2-point linear px/m scale AND 4-point road homography.",
            "Interactive click-to-mark frame calibration inside the web UI.",
            "Flags unreliable tracks instead of outputting misleading speeds.",
        ]),
        ("03", "Detect & Alert", DANGER, [
            "Configurable speed limits per zone (default 50 km/h).",
            "Classifies normal, warning, and critical exceedances.",
            "DB unique constraint prevents duplicate track violations.",
            "Saves annotated evidence snapshot JPGs + dashboard alerts.",
        ]),
        ("04", "Score & Prioritize", WARN, [
            "Transparent 0–100 risk index per monitoring zone.",
            "Weights speeding freq, violation & traffic volume, pedestrians.",
            "Never fabricates historical accident records.",
            "Exports briefing CSV/JSON reports for highway authorities.",
        ]),
    ]
    col_w = Inches(2.83)
    gap = Inches(0.23)
    for i, (num, title, accent, bullets) in enumerate(pillars):
        cx = Inches(0.65) + i * (col_w + gap)
        add_rect(s3, cx, Inches(1.68), col_w, Inches(3.85), fill=SURFACE, line=BORDER)
        add_rect(s3, cx, Inches(1.68), col_w, Inches(0.08), fill=accent)
        add_text(s3, cx + Inches(0.2), Inches(1.90), Inches(0.6), Inches(0.25), num, size=11, color=accent, bold=True, font=FONT_MONO)
        add_text(s3, cx + Inches(0.2), Inches(2.18), col_w - Inches(0.4), Inches(0.32), title, size=14, color=INK, bold=True)
        add_rect(s3, cx + Inches(0.2), Inches(2.58), col_w - Inches(0.4), Inches(0.015), fill=BORDER)
        add_bullets(s3, cx + Inches(0.2), Inches(2.74), col_w - Inches(0.4), Inches(2.6), bullets, size=10.3, space_after=9)

    # Clear scope / integrity callout
    add_rect(s3, Inches(0.65), Inches(5.80), Inches(12.03), Inches(0.95), fill=WARN_TINT, line=RGBColor(0xEB, 0xD3, 0xAA))
    add_text(s3, Inches(0.9), Inches(5.94), Inches(11.5), Inches(0.22), "HONEST PROTOTYPE BOUNDARIES", size=8.8, color=RGBColor(0x8F, 0x62, 0x18), bold=True, font=FONT_MONO)
    add_text(
        s3, Inches(0.9), Inches(6.18), Inches(11.5), Inches(0.46),
        "RuralGuard AI is a decision-support prototype. It does not directly control vehicle speed, guarantee accident prevention, or replace certified radar/lidar enforcement. "
        "Seeded demonstration records are explicitly labeled DEMO DATA and strictly separated from real YOLOv8 processing outputs (is_demo flag).",
        size=10.2, color=INK, line_spacing=1.28,
    )

    # =========================================================================
    # SLIDE 4: SYSTEM ARCHITECTURE
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "03", "System Architecture", "Modular separation across React frontend, FastAPI backend, AI pipeline & SQLite", 4)

    stages = [
        ("INPUT", "Road Video\nMP4 / AVI / MOV", "Upload + validation\nMax 200 MB\nSafe filenames", SIDEBAR),
        ("API LAYER", "FastAPI REST\nBackground Tasks", "Pydantic v2 schemas\nCORS & error guards\nOpenAPI /docs", BRAND),
        ("AI VISION", "OpenCV + YOLOv8\n+ ByteTrack", "COCO classes 2,3,5,7\nPersistent Track IDs\nAnnotated MP4 out", BRAND_SEC),
        ("SPEED & RULES", "Calibration +\nViolation Engine", "Linear or Homography\nReliability checks\nDeduplicated alerts", WARN),
        ("STORAGE", "SQLAlchemy +\nSQLite DB", "7 ORM entities\nUnique constraints\nis_demo separation", INK),
        ("DASHBOARD", "React 18 + TS\nOperations UI", "8 routes · Recharts\nLive polling · CSV/JSON\nDesktop & mobile", BRAND),
    ]
    bw = Inches(1.80)
    bgap = Inches(0.24)
    by = Inches(2.05)
    bh = Inches(2.05)
    for i, (tag, main, sub, head_c) in enumerate(stages):
        bx = Inches(0.65) + i * (bw + bgap)
        add_rect(s4, bx, by, bw, bh, fill=SURFACE, line=BORDER, line_w=0.9)
        add_rect(s4, bx, by, bw, Inches(0.32), fill=head_c)
        add_text(s4, bx, by + Inches(0.07), bw, Inches(0.2), tag, size=7.8, color=WHITE, bold=True, font=FONT_MONO, align=PP_ALIGN.CENTER)
        add_text(s4, bx + Inches(0.1), by + Inches(0.46), bw - Inches(0.2), Inches(0.60), main, size=10.5, color=INK, bold=True, align=PP_ALIGN.CENTER)
        add_rect(s4, bx + Inches(0.2), by + Inches(1.12), bw - Inches(0.4), Inches(0.012), fill=BORDER)
        add_text(s4, bx + Inches(0.08), by + Inches(1.22), bw - Inches(0.16), Inches(0.72), sub, size=8.6, color=INK_MUTED, align=PP_ALIGN.CENTER, line_spacing=1.28)
        if i < len(stages) - 1:
            ax = bx + bw + Inches(0.03)
            add_text(s4, ax, by + Inches(0.86), Inches(0.18), Inches(0.3), "→", size=14, color=BRAND, bold=True, align=PP_ALIGN.CENTER)

    # Bottom row: Database Models & Key REST Endpoints
    add_panel_with_head(s4, Inches(0.65), Inches(4.45), Inches(5.88), Inches(2.25), "DB-07", "SQLAlchemy Relational Schema (SQLite)")
    add_bullets(
        s4, Inches(0.88), Inches(4.96), Inches(5.45), Inches(1.6),
        [
            "MonitoringZone — limits, calibration JSON, risk index & factors",
            "UploadedVideo — metadata, progress, detection_mode, model",
            "VehicleDetection — frame bboxes, centroids, class, confidence",
            "SpeedMeasurement — speed, distance, duration, is_reliable",
            "SpeedViolation — UNIQUE(video_id, tracking_id), evidence JPG",
            "Alert & SystemSetting — read/ack state & live thresholds",
        ],
        size=9.5, space_after=4,
    )

    add_panel_with_head(s4, Inches(6.80), Inches(4.45), Inches(5.88), Inches(2.25), "REST", "Core FastAPI Endpoints (/api prefix)")
    add_bullets(
        s4, Inches(7.02), Inches(4.96), Inches(5.45), Inches(1.6),
        [
            "GET /api/health — DB & YOLOv8 model readiness check",
            "GET /api/dashboard/summary & /trends — KPIs & series",
            "POST /api/videos/upload & /{id}/process — async pipeline",
            "GET /api/videos/{id}/stream/raw | processed | frame-preview",
            "GET /api/violations & /{id}/evidence — snapshots & filters",
            "CRUD /api/risk-zones  ·  /api/analytics  ·  /api/reports/export",
        ],
        size=9.5, space_after=4,
    )

    # =========================================================================
    # SLIDE 5: AI DETECTION & CALIBRATED SPEED ENGINE
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "04", "AI Detection & Calibrated Speed Engine", "Real YOLOv8 + ByteTrack inference paired with perspective-aware speed estimation", 5)

    add_panel_with_head(s5, Inches(0.65), Inches(1.62), Inches(5.75), Inches(2.40), "CV-01", "Vehicle Detection & Persistent Tracking")
    add_bullets(
        s5, Inches(0.88), Inches(2.14), Inches(5.3), Inches(1.75),
        [
            "Pretrained Ultralytics YOLOv8 (yolov8n.pt, 6.2 MB cached locally).",
            "Targets 4 rural road classes: Car (2), Motorcycle (3), Bus (5), Truck (7).",
            "ByteTrack (bytetrack.yaml) maintains persistent Track IDs across frames.",
            "No silent mock fallback: if model loading fails, reports yolo_unavailable with explicit setup alert.",
        ],
        size=10.3, space_after=8,
    )

    # Formula & Calibration Methods Box
    add_panel_with_head(s5, Inches(0.65), Inches(4.22), Inches(5.75), Inches(2.50), "CAL-02", "Speed Formula & Reliability Guardrails")
    add_rect(s5, Inches(0.88), Inches(4.74), Inches(5.28), Inches(0.58), fill=BRAND_TINT, line=RGBColor(0xC2, 0xD1, 0xC8))
    add_text(s5, Inches(0.88), Inches(4.86), Inches(5.28), Inches(0.32), "Speed (km/h)  =  Distance (m)  ÷  Time (s)  ×  3.6", size=12.5, color=BRAND, bold=True, font=FONT_MONO, align=PP_ALIGN.CENTER)
    add_bullets(
        s5, Inches(0.88), Inches(5.44), Inches(5.3), Inches(1.2),
        [
            "Blends 60% direct displacement + 40% rolling median segment speed.",
            "Flags unreliable if: <4 frames, <0.20s duration, <0.40m move, speed <2 or >190 km/h, or variance ratio >0.65.",
            "Always labeled as estimated speed requiring field validation.",
        ],
        size=9.6, space_after=5,
    )

    # Right side: Homography schematic + comparison
    add_panel_with_head(s5, Inches(6.68), Inches(1.62), Inches(6.0), Inches(3.60), "FIG-01", "Perspective Calibration (4-Point Homography)")
    s5.shapes.add_picture(str(charts["homography"]), Inches(6.82), Inches(2.12), width=Inches(5.72))

    add_panel_with_head(s5, Inches(6.68), Inches(5.40), Inches(6.0), Inches(1.32), "MODES", "Two Operator-Configurable Calibration Methods")
    add_bullets(
        s5, Inches(6.90), Inches(5.88), Inches(5.6), Inches(0.8),
        [
            "2-Point Linear Scale: fast setup using one known road marker distance.",
            "4-Point Homography: corrects perspective distortion on angled roadside cameras via cv2.getPerspectiveTransform.",
        ],
        size=9.5, space_after=5,
    )

    # =========================================================================
    # SLIDE 6: VIOLATION ENGINE & RISK SCORING
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "05", "Violation Engine & Transparent Risk Scoring", "Deduplicated overspeeding detection paired with explainable location risk", 6)

    add_panel_with_head(s6, Inches(0.65), Inches(1.62), Inches(5.7), Inches(3.0), "V-01", "Configurable Violation Severity & Deduplication")
    sev_rows = [
        ("NORMAL", "≤ configured speed limit", "No violation generated", SUCCESS),
        ("WARNING", "Limit < speed < Limit + 25 km/h*", "Flagged amber + dashboard alert", WARN),
        ("CRITICAL", "Speed ≥ Limit + 25 km/h*", "Flagged crimson + evidence JPG", DANGER),
    ]
    for i, (lvl, rule, action, col) in enumerate(sev_rows):
        ry = Inches(2.16 + i * 0.72)
        add_rect(s6, Inches(0.88), ry, Inches(5.24), Inches(0.60), fill=SUBTLE, line=BORDER)
        add_rect(s6, Inches(0.88), ry, Inches(0.08), Inches(0.60), fill=col)
        add_text(s6, Inches(1.08), ry + Inches(0.10), Inches(1.15), Inches(0.22), lvl, size=9, color=col, bold=True, font=FONT_MONO)
        add_text(s6, Inches(2.25), ry + Inches(0.10), Inches(3.75), Inches(0.22), rule, size=9.8, color=INK, bold=True)
        add_text(s6, Inches(2.25), ry + Inches(0.32), Inches(3.75), Inches(0.2), action, size=8.8, color=INK_MUTED)
    add_text(s6, Inches(0.88), Inches(4.32), Inches(5.2), Inches(0.22), "*All thresholds configurable live in Settings. Default limit: 50 km/h.", size=8.4, color=INK_MUTED, font=FONT_MONO)

    add_panel_with_head(s6, Inches(0.65), Inches(4.82), Inches(5.7), Inches(1.90), "DEDUP", "Evidence Integrity & Alert Handling")
    add_bullets(
        s6, Inches(0.88), Inches(5.32), Inches(5.25), Inches(1.3),
        [
            "Unique DB constraint (video_id, tracking_id) guarantees one violation record per vehicle pass.",
            "Captures annotated frame snapshot (evidence_v{id}_t{track}.jpg) on first reliable exceedance.",
            "Alert Drawer supports unread count, severity tags, and operator Acknowledge actions.",
        ],
        size=9.9, space_after=6,
    )

    add_panel_with_head(s6, Inches(6.62), Inches(1.62), Inches(6.06), Inches(3.70), "RSK-01", "Prototype Risk Index Formula (0–100)")
    s6.shapes.add_picture(str(charts["risk_weights"]), Inches(6.80), Inches(2.14), width=Inches(5.68))

    add_panel_with_head(s6, Inches(6.62), Inches(5.48), Inches(6.06), Inches(1.24), "ETHICS", "Zero Fabricated Accident History")
    add_text(
        s6, Inches(6.85), Inches(5.96), Inches(5.6), Inches(0.65),
        "When real historical incident data is unavailable (historical_incidents = NULL), the factor is excluded "
        "and weights renormalize automatically across the 4 live monitoring indicators. Rankings reflect transparent, auditable math.",
        size=9.6, color=INK_MUTED, line_spacing=1.28,
    )

    # =========================================================================
    # SLIDE 7: APPLICATION INTERFACE SHOWCASE
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "06", "Platform Interface: Operations Console", "Geospatial Intelligence + Transportation Operations design system across 8 views", 7)

    # Screenshot frame
    add_rect(s7, Inches(0.65), Inches(1.60), Inches(8.65), Inches(5.12), fill=SURFACE, line=BORDER, line_w=1.0)
    add_rect(s7, Inches(0.65), Inches(1.60), Inches(8.65), Inches(0.32), fill=SIDEBAR)
    add_text(s7, Inches(0.82), Inches(1.67), Inches(6.5), Inches(0.18), "LIVE SCREENSHOT  //  RURALGUARD AI  ·  ANALYTICS VIEW (1440×900)", size=7.8, color=RAIL_INK, font=FONT_MONO)
    if OVERVIEW_SHOT.exists():
        from PIL import Image
        with Image.open(OVERVIEW_SHOT) as im:
            iw, ih = im.size
        box_w, box_h = 8.45, 4.62
        scale = min(box_w / iw, box_h / ih)
        draw_w, draw_h = iw * scale, ih * scale
        off_x = 0.75 + (box_w - draw_w) / 2
        off_y = 2.01 + (box_h - draw_h) / 2
        s7.shapes.add_picture(str(OVERVIEW_SHOT), Inches(off_x), Inches(off_y), width=Inches(draw_w), height=Inches(draw_h))
    else:
        add_text(s7, Inches(1.0), Inches(3.8), Inches(7.8), Inches(0.5), "Live screenshot available in docs/screenshots/", size=12, color=INK_MUTED, align=PP_ALIGN.CENTER)

    # Right panel listing all 8 routes
    add_panel_with_head(s7, Inches(9.55), Inches(1.60), Inches(3.13), Inches(5.12), "UI-08", "All 8 Connected Views")
    routes = [
        ("Overview", "M-01–M-05 KPI strip, trends, P1–P5 risk"),
        ("Zone Board", "Table/grid checkpoint ops + event stream"),
        ("Video Analysis", "Upload, frame calibration, AI playback"),
        ("Violations", "Paginated ledger, sort, Prev/Next modal"),
        ("Risk Zones", "Segmented RiskMeter + factor points"),
        ("Analytics", "Dual-axis trend, 24h profile, histograms"),
        ("Reports", "A4 briefing sheet, CSV / JSON / Print"),
        ("Settings", "Grouped thresholds, diagnostics, demo"),
    ]
    for i, (rname, rdesc) in enumerate(routes):
        ry = Inches(2.10 + i * 0.56)
        add_text(s7, Inches(9.75), ry, Inches(2.75), Inches(0.20), f"{i+1}.  {rname}", size=9.8, color=BRAND, bold=True)
        add_text(s7, Inches(9.75), ry + Inches(0.21), Inches(2.75), Inches(0.22), rdesc, size=8.4, color=INK_MUTED)
        if i < len(routes) - 1:
            add_rect(s7, Inches(9.75), ry + Inches(0.49), Inches(2.70), Inches(0.01), fill=BORDER)

    # =========================================================================
    # SLIDE 8: ANALYTICS & DEMO DATA RESULTS
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "07", "Prototype Analytics & Results  [DEMO DATA]", "Live SQLite aggregates from the pre-seeded demonstration dataset (is_demo = True)", 8)

    # KPI strip
    kpis = [
        ("VEHICLES TRACKED", "153", "Across 5 rural zones", INK),
        ("SPEED VIOLATIONS", "42", "27.5% exceedance rate", DANGER),
        ("AVG EST. SPEED", "47.9", "km/h calibrated mean", BRAND),
        ("HIGH/CRIT ZONES", "3 / 5", "NH-48, SH-17, Kaveri", WARN),
        ("DEMO ORIGIN", "SEEDED", "Zero fabricated incidents", INK_MUTED),
    ]
    kw = Inches(2.29)
    kgap = Inches(0.145)
    for i, (kl, kv, ks, kc) in enumerate(kpis):
        kx = Inches(0.65) + i * (kw + kgap)
        add_rect(s8, kx, Inches(1.56), kw, Inches(1.02), fill=SURFACE, line=BORDER)
        add_text(s8, kx + Inches(0.16), Inches(1.68), kw - Inches(0.32), Inches(0.18), kl, size=7.8, color=INK_MUTED, font=FONT_MONO, bold=True)
        add_text(s8, kx + Inches(0.16), Inches(1.89), kw - Inches(0.32), Inches(0.38), kv, size=21, color=kc, bold=True, font=FONT_MONO)
        add_text(s8, kx + Inches(0.16), Inches(2.28), kw - Inches(0.32), Inches(0.2), ks, size=8.3, color=INK_MUTED)

    # Two charts side by side
    add_rect(s8, Inches(0.65), Inches(2.74), Inches(5.90), Inches(2.58), fill=SURFACE, line=BORDER)
    s8.shapes.add_picture(str(charts["speed_dist"]), Inches(0.75), Inches(2.80), width=Inches(5.68))

    add_rect(s8, Inches(6.78), Inches(2.74), Inches(5.90), Inches(2.58), fill=SURFACE, line=BORDER)
    s8.shapes.add_picture(str(charts["vehicle_classes"]), Inches(6.88), Inches(2.80), width=Inches(5.68))

    # Bottom ranked zone strip
    add_panel_with_head(s8, Inches(0.65), Inches(5.48), Inches(12.03), Inches(1.30), "RANK", "Configured Monitoring Zones — Prototype Risk Scores (DEMO DATA)")
    zone_rank = [
        ("P1", "NH-48 Village School Crossing", "82.8", "Limit 40 km/h", DANGER),
        ("P2", "SH-17 Market Junction", "77.4", "Limit 50 km/h", DANGER),
        ("P3", "Kaveri Rural Bridge Approach", "61.5", "Limit 45 km/h", RGBColor(0xC7, 0x6D, 0x2E)),
        ("P4", "MDR-12 Blind Curve Corridor", "49.9", "Limit 50 km/h", WARN),
        ("P5", "NH-66 Outer Highway Straight", "43.5", "Limit 60 km/h", WARN),
    ]
    zw = Inches(2.26)
    for i, (rk, zn, zs, zl, zc) in enumerate(zone_rank):
        zx = Inches(0.80) + i * Inches(2.38)
        add_rect(s8, zx, Inches(5.98), zw, Inches(0.66), fill=SUBTLE, line=BORDER)
        add_rect(s8, zx, Inches(5.98), Inches(0.06), Inches(0.66), fill=zc)
        add_text(s8, zx + Inches(0.14), Inches(6.04), Inches(1.35), Inches(0.2), f"{rk} · {zs}", size=9.2, color=zc, bold=True, font=FONT_MONO)
        add_text(s8, zx + Inches(0.14), Inches(6.24), zw - Inches(0.22), Inches(0.2), zn, size=8.0, color=INK, bold=True)
        add_text(s8, zx + Inches(0.14), Inches(6.42), zw - Inches(0.22), Inches(0.18), zl, size=7.6, color=INK_MUTED, font=FONT_MONO)

    # =========================================================================
    # SLIDE 9: TECH STACK, SECURITY & TESTING
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "08", "Technology Stack, Security & Verification", "Production-grade tooling, safety controls, and executed test results", 9)

    stacks = [
        ("FRONTEND", [
            "React 18 + TypeScript 5 + Vite 6",
            "Tailwind CSS 3 (custom civic tokens)",
            "Recharts (dual-axis & aligned charts)",
            "React Router v6 + Axios REST client",
            "Lucide icons + IBM Plex Sans & Mono",
        ]),
        ("BACKEND & DB", [
            "Python 3.12 + FastAPI + Uvicorn",
            "Pydantic v2 request/response schemas",
            "SQLAlchemy 2 ORM + SQLite database",
            "Async BackgroundTasks video jobs",
            "CSV / JSON streaming report exports",
        ]),
        ("AI & VISION", [
            "OpenCV VideoCapture & VideoWriter",
            "Ultralytics YOLOv8 (yolov8n.pt)",
            "ByteTrack multi-frame ID tracking",
            "NumPy + perspective homography",
            "ffmpeg H.264 transcode (when installed)",
        ]),
    ]
    sw = Inches(3.84)
    for i, (st, items) in enumerate(stacks):
        sx = Inches(0.65) + i * Inches(4.09)
        add_panel_with_head(s9, sx, Inches(1.62), sw, Inches(2.25), f"0{i+1}", st)
        add_bullets(s9, sx + Inches(0.2), Inches(2.12), sw - Inches(0.38), Inches(1.65), items, size=10.1, space_after=6.5)

    # Security panel
    add_panel_with_head(s9, Inches(0.65), Inches(4.12), Inches(5.88), Inches(2.60), "SEC", "Security & Reliability Controls")
    add_bullets(
        s9, Inches(0.88), Inches(4.62), Inches(5.45), Inches(1.95),
        [
            "Strict upload extension whitelist (.mp4, .avi, .mov) & 200 MB limit.",
            "Filename sanitization & safe_resolve_child() path traversal protection.",
            "Media served through validated API routes (no unrestricted filesystem mount).",
            "Environment-based CORS & zero hardcoded secrets.",
            "DB transaction handling & UNIQUE constraint duplicate prevention.",
        ],
        size=9.9, space_after=6.5,
    )

    # Executed Tests panel (green accent!)
    add_panel_with_head(s9, Inches(6.80), Inches(4.12), Inches(5.88), Inches(2.60), "QA", "Executed Test & Verification Results")
    qa_metrics = [
        ("13 / 13 PASSED", "Backend pytest suite (1.82s) — API, DB, speed math, dedup, risk"),
        ("BUILD OK", "TypeScript + Vite production bundle (tsc -b && vite build, 4.91s)"),
        ("YOLO READY", "yolov8n.pt (6.2 MB) verified loaded + ByteTrack smoke test passed"),
        ("0 ERRORS", "Live browser QA across all 8 routes (1440×900 & 390×844), 50 HTTP reqs"),
    ]
    for i, (badge, desc) in enumerate(qa_metrics):
        qy = Inches(4.64 + i * 0.48)
        add_rect(s9, Inches(7.02), qy, Inches(1.38), Inches(0.34), fill=BRAND_TINT, line=RGBColor(0xBD, 0xD7, 0xCB))
        add_text(s9, Inches(7.02), qy + Inches(0.08), Inches(1.38), Inches(0.2), badge, size=7.8, color=SUCCESS, bold=True, font=FONT_MONO, align=PP_ALIGN.CENTER)
        add_text(s9, Inches(8.54), qy + Inches(0.07), Inches(3.96), Inches(0.26), desc, size=9.1, color=INK)

    # =========================================================================
    # SLIDE 10: LIMITATIONS, ROADMAP & THANK YOU
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "09", "Limitations, Roadmap & Closing", "Engineering honesty and path to real-world rural highway deployment", 10)

    add_panel_with_head(s10, Inches(0.65), Inches(1.62), Inches(5.85), Inches(2.45), "LIM", "Current Prototype Limitations")
    add_bullets(
        s10, Inches(0.88), Inches(2.12), Inches(5.4), Inches(1.85),
        [
            "Monocular video speed estimation is sensitive to camera angle, vibration, occlusion, and low-light blur.",
            "Prototype notifications are dashboard-only (no SMS, WhatsApp, or police dispatch integration yet).",
            "Processes uploaded video clips; live RTSP/ONVIF roadside camera ingestion is planned next.",
            "Requires field calibration validation before any operational enforcement use.",
        ],
        size=10.0, space_after=7,
    )

    add_panel_with_head(s10, Inches(6.78), Inches(1.62), Inches(5.90), Inches(2.45), "NEXT", "Future Deployment Roadmap")
    steps = [
        ("PHASE 1", "Live RTSP / Edge AI on Jetson-class roadside nodes"),
        ("PHASE 2", "Auto-calibration via lane markings & vanishing points"),
        ("PHASE 3", "Multi-camera corridor travel-time speed averaging"),
        ("PHASE 4", "PostgreSQL + TimescaleDB for district-wide scaling"),
    ]
    for i, (ph, txt) in enumerate(steps):
        sy = Inches(2.16 + i * 0.44)
        add_rect(s10, Inches(7.00), sy, Inches(0.86), Inches(0.30), fill=BRAND)
        add_text(s10, Inches(7.00), sy + Inches(0.06), Inches(0.86), Inches(0.18), ph, size=7.5, color=WHITE, bold=True, font=FONT_MONO, align=PP_ALIGN.CENTER)
        add_text(s10, Inches(7.98), sy + Inches(0.05), Inches(4.5), Inches(0.24), txt, size=9.8, color=INK)

    # Dark closing band with Demo/Pitch & Team placeholders
    add_rect(s10, Inches(0.65), Inches(4.36), Inches(12.03), Inches(2.38), fill=SIDEBAR)
    add_rect(s10, Inches(0.65), Inches(4.36), Inches(0.10), Inches(2.38), fill=WARN)
    add_text(s10, Inches(1.02), Inches(4.62), Inches(7.2), Inches(0.55), "Thank You — Questions & Live Demo", size=24, color=WHITE, bold=True)
    add_text(s10, Inches(1.02), Inches(5.18), Inches(7.0), Inches(0.32), "Predict Risk. Control Speed. Save Lives.", size=13, color=WARN, bold=True, font=FONT_MONO)

    add_text(s10, Inches(1.02), Inches(5.78), Inches(6.2), Inches(0.22), "DEMO & SUBMISSION LINKS (PLACEHOLDERS)", size=8, color=RAIL_MUTED, font=FONT_MONO, bold=True)
    add_text(s10, Inches(1.02), Inches(6.02), Inches(6.8), Inches(0.52), "Live Demo: [INSERT DEMO VIDEO LINK]   ·   Pitch Deck: [INSERT LINK]\nAPI Docs: http://127.0.0.1:8000/docs   ·   App: http://127.0.0.1:5173", size=9.5, color=RAIL_INK, line_spacing=1.35)

    add_rect(s10, Inches(8.25), Inches(4.66), Inches(0.015), Inches(1.78), fill=RGBColor(0x3B, 0x4D, 0x46))
    add_text(s10, Inches(8.55), Inches(4.74), Inches(3.8), Inches(0.22), "TEAM MEMBERS", size=8, color=RAIL_MUTED, font=FONT_MONO, bold=True)
    add_text(
        s10, Inches(8.55), Inches(5.04), Inches(3.85), Inches(1.4),
        "•  [Member 1 — AI / Computer Vision]\n"
        "•  [Member 2 — Backend & Database]\n"
        "•  [Member 3 — Frontend & UI/UX]\n"
        "•  [Member 4 — Testing & Research]",
        size=10.2, color=RAIL_INK, line_spacing=1.55,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT_PATH))
    return OUTPUT_PATH


if __name__ == "__main__":
    out = build_deck()
    print(f"SAVED: {out} ({out.stat().st_size} bytes)")
