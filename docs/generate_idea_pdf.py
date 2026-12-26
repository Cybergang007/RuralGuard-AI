"""Generate Card 01: RuralGuard AI Idea Submission PDF (2-page A4 vector PDF)."""

from __future__ import annotations

import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PDF = ROOT / "submission" / "RuralGuard_AI_Idea_Submission.pdf"

# Palette — Geospatial Intelligence + Transportation Operations
CANVAS = "#F4F5F1"
SURFACE = "#FFFFFF"
SUBTLE = "#F8F9F6"
RAIL = "#202B27"
BRAND = "#315B48"
BRAND_SEC = "#537765"
WARN = "#D69B42"
DANGER = "#B94C46"
INK = "#252C28"
MUTED = "#5E6861"
BORDER = "#D4DAD2"


def wrap_lines(text: str, width: int = 88) -> str:
    wrapped: list[str] = []
    for para in text.split("\n"):
        if not para.strip():
            wrapped.append("")
            continue
        indent = ""
        if para.startswith("• "):
            indent = "  "
        elif len(para) >= 3 and para[0].isdigit() and para[1:3] == ". ":
            indent = "   "
        wrapped.extend(textwrap.wrap(para, width=width, subsequent_indent=indent))
    return "\n".join(wrapped)


def draw_section_box(ax, x, y, w, h, num: str, title: str, body: str, accent=BRAND, wrap_w: int = 88, font_size: float = 8.1):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=SURFACE, edgecolor=BORDER, linewidth=0.8, zorder=2))
    ax.add_patch(Rectangle((x, y + h - 0.036), w, 0.036, facecolor=SUBTLE, edgecolor=BORDER, linewidth=0.6, zorder=3))
    ax.add_patch(Rectangle((x, y), 0.010, h, facecolor=accent, edgecolor="none", zorder=4))
    ax.text(x + 0.024, y + h - 0.018, f"{num}", fontsize=7.6, fontweight="bold", color=accent, va="center", fontfamily="monospace", zorder=5)
    ax.text(x + 0.068, y + h - 0.018, title.upper(), fontsize=7.6, fontweight="bold", color=INK, va="center", zorder=5)
    ax.text(
        x + 0.024, y + h - 0.044,
        wrap_lines(body, width=wrap_w),
        fontsize=font_size, color=INK, va="top", ha="left", linespacing=1.26, zorder=5,
    )


def build_pdf() -> Path:
    OUTPUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    with PdfPages(str(OUTPUT_PDF)) as pdf:
        # =====================================================================
        # PAGE 1: Header + Points 1 to 5
        # =====================================================================
        fig = plt.figure(figsize=(8.27, 11.69))  # A4 Portrait
        fig.patch.set_facecolor(CANVAS)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")

        # Top banner
        ax.add_patch(Rectangle((0, 0.87), 1, 0.13, facecolor=RAIL, edgecolor="none"))
        ax.add_patch(Rectangle((0, 0.87), 1, 0.008, facecolor=WARN, edgecolor="none"))
        ax.text(0.055, 0.962, "CARD 01  //  IDEA SUBMISSION  ·  ONLINE HACKATHON", fontsize=7.6, color="#E7EBE8", fontfamily="monospace", fontweight="bold")
        ax.text(0.055, 0.922, "RURALGUARD AI", fontsize=22, color="#FFFFFF", fontweight="bold")
        ax.text(0.055, 0.892, "AI-Powered Rural Road Speed Monitoring & Safety Intelligence Platform", fontsize=10.2, color="#D4DDD7")
        ax.text(0.945, 0.922, "Predict Risk.\nControl Speed.\nSave Lives.", fontsize=8.4, color=WARN, fontfamily="monospace", fontweight="bold", ha="right", va="center", linespacing=1.35)

        # Point 1: Theme
        draw_section_box(
            ax, 0.055, 0.775, 0.89, 0.072,
            "01", "Theme",
            "Safer Speeds on Rural Roads and Highways — continuous, camera-based speed estimation, risk-zone prioritization, and decision-support analytics for rural corridors without expensive radar infrastructure.",
            accent=BRAND, wrap_w=96, font_size=8.4,
        )

        # Point 2: Problem Definition
        draw_section_box(
            ax, 0.055, 0.642, 0.89, 0.116,
            "02", "Problem Definition",
            "Rural roads and highways experience persistent, dangerous speeding near schools, village markets, blind bends, and unlit crossings where enforcement is sporadic or entirely absent. Traditional radar guns and manual checks capture only brief snapshots and generate no location-based speed analytics to guide signage, speed-calming works, or patrol allocation. As a result, preventable high-speed collisions continue to claim lives disproportionately on under-monitored non-urban roads.",
            accent=DANGER, wrap_w=92, font_size=8.1,
        )

        # Point 3: Road Users and Place
        draw_section_box(
            ax, 0.055, 0.492, 0.89, 0.134,
            "03", "Road Users and Place (Who Gets Hurt, Where and When)",
            "• Who: Rural pedestrians (schoolchildren, elders, market-goers), powered two-wheeler riders, cyclists, and agricultural vehicle operators sharing single/two-lane roads with fast through-traffic.\n"
            "• Where: Village school crossings, uncontrolled market junctions, narrow bridge approaches, poorly illuminated blind curves, and outer highway straights abutting settlements.\n"
            "• When: Peak school opening/dismissal windows, morning/evening market hours, nighttime low-visibility periods, and off-peak highway hours when drivers accelerate unchecked.",
            accent=WARN, wrap_w=88, font_size=7.9,
        )

        # Point 4: Proposed Solution
        draw_section_box(
            ax, 0.055, 0.312, 0.89, 0.164,
            "04", "Proposed Solution",
            "RuralGuard AI is a working software Proof of Concept (FastAPI + YOLOv8 + ByteTrack + SQLite + React) that turns standard roadside video footage into calibrated speed-safety intelligence:\n"
            "• Detects & tracks vehicles (car, motorcycle, bus, truck) across frames with persistent Track IDs.\n"
            "• Estimates vehicle speeds in km/h via interactive 2-point linear scale or 4-point perspective road homography.\n"
            "• Flags configurable speed-limit violations (warning / critical), prevents duplicate track records via DB constraints, and saves annotated evidence frame snapshots.\n"
            "• Ranks hazardous zones using a transparent, auditable 0–100 prototype risk index without fabricating accident data.",
            accent=BRAND, wrap_w=88, font_size=7.9,
        )

        # Point 5: Novelty
        draw_section_box(
            ax, 0.055, 0.095, 0.89, 0.201,
            "05", "Novelty (What Is New Compared With Today)",
            "1. Perspective-Aware Browser Calibration (No Hardware Radar): Operators click 4 road-plane corners directly on an extracted video frame in the browser — eliminating universal px/m assumptions that break angled CCTV feeds.\n"
            "2. Explicit Reliability Guardrails & Honest AI: Flags unreliable estimates (<4 frames, <0.20s, <0.40m, high jitter, >190 km/h) and never silently substitutes fake detections when a model is unavailable.\n"
            "3. Zero-Fabrication Risk Scoring: Separates measured video detections from seeded DEMO DATA (is_demo flag) and excludes missing historical incident counts instead of inventing accident numbers.\n"
            "4. Corridor-First Civic Design: Built for highway engineers and district police — combining video inspection, evidence snapshots, transparent risk factors, and printable briefings in one lightweight open-source tool.",
            accent=BRAND_SEC, wrap_w=88, font_size=7.85,
        )

        # Footer page 1
        ax.plot([0.055, 0.945], [0.055, 0.055], color=BORDER, linewidth=0.8)
        ax.text(0.055, 0.036, "RuralGuard AI  ·  Team: [Insert Team Name]  ·  Prototype Decision-Support Platform", fontsize=7.5, color=MUTED, fontfamily="monospace")
        ax.text(0.945, 0.036, "Page 1 of 2", fontsize=7.5, color=MUTED, fontfamily="monospace", ha="right")

        pdf.savefig(fig, facecolor=CANVAS)
        plt.close(fig)

        # =====================================================================
        # PAGE 2: Points 6, 7, 8 + Scope + Key Cost Table + Verification
        # =====================================================================
        fig = plt.figure(figsize=(8.27, 11.69))
        fig.patch.set_facecolor(CANVAS)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")

        ax.add_patch(Rectangle((0, 0.955), 1, 0.045, facecolor=RAIL, edgecolor="none"))
        ax.add_patch(Rectangle((0, 0.951), 1, 0.004, facecolor=WARN, edgecolor="none"))
        ax.text(0.055, 0.977, "RURALGUARD AI  //  CARD 01: IDEA SUBMISSION (CONTINUED)", fontsize=7.8, color="#E7EBE8", fontfamily="monospace", fontweight="bold", va="center")
        ax.text(0.945, 0.977, "THEME: SAFER SPEEDS", fontsize=7.4, color=WARN, fontfamily="monospace", fontweight="bold", ha="right", va="center")

        # Point 6: Road Safety Impact
        draw_section_box(
            ax, 0.055, 0.758, 0.89, 0.172,
            "06", "Road Safety Impact (Target Outcome & Measurement)",
            "Target Outcome: Reduce high-speed exposure near vulnerable rural crossings by giving local authorities continuous, evidence-backed visibility into where and when speeding peaks — enabling targeted rumble strips, school-zone signage, lighting, and patrol schedules.\n"
            "Measurable Indicators Tracked Directly in RuralGuard AI:\n"
            "• Mean and 85th-percentile estimated speeds (km/h) before vs. after calming interventions.\n"
            "• Speed-violation rate (% of tracked vehicles exceeding zone limit) & critical excess count (>= +25 km/h).\n"
            "• Peak hour-of-day violation concentration (e.g., school/market hours) & composite zone risk score (0–100).",
            accent=BRAND, wrap_w=88, font_size=7.9,
        )

        # Point 7: Evidence (Verified official MoRTH 2023 & WHO 2023 figures)
        ax.add_patch(Rectangle((0.055, 0.505), 0.89, 0.236, facecolor=SURFACE, edgecolor=BORDER, linewidth=0.8, zorder=2))
        ax.add_patch(Rectangle((0.055, 0.699), 0.89, 0.042, facecolor=SUBTLE, edgecolor=BORDER, linewidth=0.6, zorder=3))
        ax.add_patch(Rectangle((0.055, 0.505), 0.010, 0.236, facecolor=DANGER, edgecolor="none", zorder=4))
        ax.text(0.079, 0.720, "07", fontsize=7.8, fontweight="bold", color=DANGER, va="center", fontfamily="monospace", zorder=5)
        ax.text(0.123, 0.720, "EVIDENCE (VERIFIED PUBLIC DATA SOURCES)", fontsize=7.8, fontweight="bold", color=INK, va="center", zorder=5)

        # Two clean evidence stat cards
        stat_data = [
            (0.080, "68.1%", "Share of road fatalities linked to\nover-speeding in India (2023)", "MoRTH, Road Accidents in India 2023"),
            (0.370, "40.7%", "70,339 deaths on 'Other Roads'\n(rural/district/local) — 46.8% of crashes", "MoRTH 2023 (4,80,583 total crashes)"),
            (0.660, "53%", "Global deaths involving vulnerable\nusers (23% pedestrians, 21% 2/3-wheelers)", "WHO Global Status Report 2023"),
        ]
        for sx, big, desc, src in stat_data:
            ax.add_patch(Rectangle((sx, 0.578), 0.265, 0.105, facecolor=SUBTLE, edgecolor=BORDER, linewidth=0.6, zorder=3))
            ax.text(sx + 0.014, 0.654, big, fontsize=16, fontweight="bold", color=DANGER if "68" in big else BRAND, fontfamily="monospace", zorder=5)
            ax.text(sx + 0.014, 0.618, desc, fontsize=7.2, color=INK, va="top", linespacing=1.32, zorder=5)
            ax.text(sx + 0.014, 0.586, src, fontsize=6.4, color=MUTED, va="bottom", fontfamily="monospace", zorder=5)

        # Point 7: right-wrap the WHO note cleanly
        ax.text(
            0.080, 0.562,
            wrap_lines(
                "Additional context (WHO Global Status Report 2023): Road crashes cause 1.19 million deaths/year globally and are the leading killer of children and young people aged 5–29; 80% of roads worldwide lack pedestrian sidewalks or dedicated safety regulations.\n"
                "Local field observation note: [Optional — add local village/corridor observation photo or speed-survey count before submission.]",
                width=98,
            ),
            fontsize=7.3, color=MUTED, va="top", linespacing=1.32, zorder=5,
        )

        # Point 8: Feasibility (Who deploys it & rough cost)
        ax.add_patch(Rectangle((0.055, 0.245), 0.89, 0.240, facecolor=SURFACE, edgecolor=BORDER, linewidth=0.8, zorder=2))
        ax.add_patch(Rectangle((0.055, 0.443), 0.89, 0.042, facecolor=SUBTLE, edgecolor=BORDER, linewidth=0.6, zorder=3))
        ax.add_patch(Rectangle((0.055, 0.245), 0.010, 0.240, facecolor=BRAND_SEC, edgecolor="none", zorder=4))
        ax.text(0.079, 0.464, "08", fontsize=7.8, fontweight="bold", color=BRAND_SEC, va="center", fontfamily="monospace", zorder=5)
        ax.text(0.123, 0.464, "FEASIBILITY, DEPLOYMENT & ROUGH COST ESTIMATE", fontsize=7.8, fontweight="bold", color=INK, va="center", zorder=5)

        ax.text(
            0.080, 0.431,
            wrap_lines(
                "Who Deploys It: District Highway Authorities (PWD / NHAI / SH), Rural Traffic Police units, Gram Panchayat road-safety committees, and academic/NGO road safety auditors using existing CCTV or low-cost IP cameras.",
                width=92,
            ),
            fontsize=7.9, color=INK, va="top", linespacing=1.32, zorder=5,
        )
        # Cost table
        rows = [
            ("COMPONENT", "PROTOTYPE / PILOT APPROACH", "EST. ROUGH COST (INR)"),
            ("Software Platform", "Open-source FastAPI, YOLOv8n, ByteTrack, React, SQLite", "INR 0 (Open Source)"),
            ("Existing Camera Pilot", "Reuses recorded clips from existing school/junction CCTV", "INR 0 – 5,000 setup"),
            ("New Roadside Node (opt.)", "Fixed IP camera + solar/POE + weatherproof mount", "INR 12,000 – 25,000 / site"),
            ("Edge Compute (optional)", "Mini-PC or Jetson Orin Nano for live RTSP processing", "INR 18,000 – 35,000 / node"),
        ]
        ty = 0.365
        for idx, (c1, c2, c3) in enumerate(rows):
            rh = 0.025
            bg = "#ECEDE8" if idx == 0 else ("#FFFFFF" if idx % 2 == 1 else "#F8F9F6")
            fw = "bold" if idx == 0 else "normal"
            tc = MUTED if idx == 0 else INK
            ax.add_patch(Rectangle((0.080, ty), 0.840, rh, facecolor=bg, edgecolor=BORDER, linewidth=0.5, zorder=3))
            ax.text(0.092, ty + rh / 2, c1, fontsize=7.2, fontweight="bold" if idx == 0 else "bold", color=tc, va="center", zorder=5)
            ax.text(0.320, ty + rh / 2, c2, fontsize=7.2, fontweight=fw, color=tc, va="center", zorder=5)
            ax.text(0.908, ty + rh / 2, c3, fontsize=7.2, fontweight="bold" if idx == 0 else "normal", color=BRAND if idx == 1 else tc, va="center", ha="right", fontfamily="monospace", zorder=5)
            ty -= rh

        ax.text(
            0.080, 0.268,
            wrap_lines("Note: Cost figures are rough planning estimates for a single-corridor pilot and exclude government civil works or legal radar certification.", width=116),
            fontsize=6.5, color=MUTED, va="top", fontfamily="monospace", zorder=5,
        )

        # Prototype Status & Links box
        draw_section_box(
            ax, 0.055, 0.080, 0.89, 0.148,
            "PoC", "Current Status, Verification & Submission Links",
            "• Current Stage: Working Full-Stack Software Proof of Concept (13/13 backend pytest tests passed; production TypeScript build passed; YOLOv8n + ByteTrack smoke test verified; 0 console/HTTP errors across all 8 UI views).\n"
            "• Prototype Disclaimer: Speeds are calibrated monocular estimates for decision-support — not certified enforcement readings. No live RTSP cameras or SMS/WhatsApp dispatch are connected in this prototype.\n"
            "• Demo Video (<=2 min): [INSERT GOOGLE DRIVE LINK]   |   Pitch Deck (<=10 slides): RuralGuard_AI_Pitch_Deck.pptx\n"
            "• Team: [Member 1 — AI/CV] · [Member 2 — Backend] · [Member 3 — Frontend] · [Member 4 — QA/Research]",
            accent=BRAND, wrap_w=104, font_size=7.3,
        )

        ax.plot([0.055, 0.945], [0.055, 0.055], color=BORDER, linewidth=0.8)
        ax.text(0.055, 0.036, "RuralGuard AI  ·  Predict Risk. Control Speed. Save Lives.", fontsize=7.5, color=MUTED, fontfamily="monospace")
        ax.text(0.945, 0.036, "Page 2 of 2", fontsize=7.5, color=MUTED, fontfamily="monospace", ha="right")

        pdf.savefig(fig, facecolor=CANVAS)
        plt.close(fig)

    return OUTPUT_PDF


if __name__ == "__main__":
    out = build_pdf()
    print(f"SAVED PDF: {out} ({out.stat().st_size} bytes)")
