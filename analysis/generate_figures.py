#!/usr/bin/env python3
"""Menghasilkan 8 gambar vektor mutu publikasi (PDF + PNG pratinjau) untuk naskah COMPAG
langsung dari analysis/stats_summary.json dan analysis/master_coded_1211.csv.
Tipografi 100% seragam Charis SIL + STIX agar identik dengan teks, tabel, dan standar COMPAG,
bebas kode internal repo, serta diperkaya ilustrasi visual skematis.
"""
import csv
import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.font_manager as fm
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
ANALYSIS = ROOT / "analysis"
FIGS_DIR = ROOT / "manuscript/figs"
PREV_DIR = FIGS_DIR / "preview"
FIGS_DIR.mkdir(parents=True, exist_ok=True)
PREV_DIR.mkdir(parents=True, exist_ok=True)

# Register Charis SIL (exact Elsevier COMPAG font) directly with Matplotlib
CHARIS_DIR = Path("/Users/user/Library/Fonts")
for fname in [
    "Craft-charissil-CharisSIL-Regular.ttf",
    "Craft-charissil-CharisSIL-Bold.ttf",
    "Craft-charissil-CharisSIL-Italic.ttf",
    "Craft-charissil-CharisSIL-BoldItalic.ttf",
]:
    fpath = CHARIS_DIR / fname
    if fpath.exists():
        fm.fontManager.addfont(str(fpath))

mpl.rcParams.update({
    "font.family": "Charis SIL",
    "font.serif": ["Charis SIL", "Charter", "STIX Two Text"],
    "mathtext.fontset": "stix",
    "font.size": 8.4,
    "axes.titlesize": 9.0,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.4,
    "axes.labelweight": "bold",
    "xtick.labelsize": 7.7,
    "ytick.labelsize": 7.7,
    "legend.fontsize": 7.2,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.85,
    "grid.color": "#DCE1E6",
    "grid.linewidth": 0.55,
    "grid.linestyle": "--",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

PAL = {
    "navy": "#1B4965",
    "teal": "#2A9D8F",
    "blue": "#3A86C8",
    "sky": "#7FB3D5",
    "amber": "#E9A825",
    "coral": "#D95D39",
    "crimson": "#B23A48",
    "plum": "#6D597A",
    "slate": "#5C677D",
    "lightgrey": "#EEF1F4",
    "mint": "#E6F5F1",
    "cream": "#FDF7E7",
    "rose": "#FDEEEE",
    "ice": "#EDF4FB",
}

ID_ORDER = [
    "I0_none_single_view",
    "I5_density_or_regression_no_id",
    "I1_2d_motion_tracking",
    "I2_2d_appearance_reid_tracking",
    "I3_3d_geometric_registration",
    "I4_hybrid_2d3d_or_cross_side",
]
ID_SHORT = {
    "I0_none_single_view": "I0: Single-view\n(no ID)",
    "I5_density_or_regression_no_id": "I5: Density /\nregression (no ID)",
    "I1_2d_motion_tracking": "I1: 2D motion\ntracking",
    "I2_2d_appearance_reid_tracking": "I2: 2D appearance\n/ Re-ID tracking",
    "I3_3d_geometric_registration": "I3: 3D geometric\nregistration",
    "I4_hybrid_2d3d_or_cross_side": "I4: Hybrid 2D–3D\n/ cross-side",
}
ID_ONELINE = {
    "I0_none_single_view": "I0: Single-view (no ID)",
    "I5_density_or_regression_no_id": "I5: Density / regression (no ID)",
    "I1_2d_motion_tracking": "I1: 2D motion tracking",
    "I2_2d_appearance_reid_tracking": "I2: 2D appearance / Re-ID",
    "I3_3d_geometric_registration": "I3: 3D geometric registration",
    "I4_hybrid_2d3d_or_cross_side": "I4: Hybrid 2D–3D / cross-side",
}
ID_COLORS = {
    "I0_none_single_view": "#9AA5B1",
    "I5_density_or_regression_no_id": "#CBD2D9",
    "I1_2d_motion_tracking": "#5FA8D3",
    "I2_2d_appearance_reid_tracking": "#2E6F9E",
    "I3_3d_geometric_registration": "#2A9D8F",
    "I4_hybrid_2d3d_or_cross_side": "#D95D39",
}

CLASS_ORDER = [
    "C0_single_class_aggregate",
    "C1_ripeness_maturity_classes",
    "C2_size_weight_grade_classes",
    "C3_occlusion_defect_or_phenology_classes",
    "C4_combined_multiattr",
]
CLASS_SHORT = {
    "C0_single_class_aggregate": "C0\nAggregate",
    "C1_ripeness_maturity_classes": "C1\nRipeness",
    "C2_size_weight_grade_classes": "C2\nSize/grade",
    "C3_occlusion_defect_or_phenology_classes": "C3\nOccl./defect",
    "C4_combined_multiattr": "C4\nMulti-attr.",
}


def save_fig(fig, stem):
    fig.savefig(FIGS_DIR / f"{stem}.pdf", bbox_inches="tight", dpi=300)
    fig.savefig(PREV_DIR / f"{stem}.png", bbox_inches="tight", dpi=180)
    plt.close(fig)
    print(f"Saved {stem}.pdf & preview/{stem}.png")


def draw_box(ax, x, y, w, h, title, body="", fc="#FFFFFF", ec="#1B4965", lw=1.0,
             title_fs=7.5, body_fs=6.8, align="center", pad=0.015, radius=0.012,
             title_color="#102A43", body_color="#243B53", title_y_frac=0.77, body_y_frac=0.36,
             linespacing=1.18):
    box = mpatches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.003,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
    )
    ax.add_patch(box)
    tx = x + w / 2 if align == "center" else x + pad
    if body:
        ax.text(tx, y + h * title_y_frac, title, ha=align, va="center",
                fontsize=title_fs, fontweight="bold", color=title_color, zorder=4)
        ax.text(tx, y + h * body_y_frac, body, ha=align, va="center",
                fontsize=body_fs, color=body_color, linespacing=linespacing, zorder=4)
    else:
        ax.text(tx, y + h / 2, title, ha=align, va="center",
                fontsize=title_fs, fontweight="bold", color=title_color, linespacing=linespacing, zorder=4)


def arrow(ax, x1, y1, x2, y2, color="#334E68", lw=1.1):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.22,head_length=0.34",
                        color=color, lw=lw, shrinkA=0, shrinkB=0),
        zorder=5
    )


# ---------------------------------------------------------------------------
# FIG 1: PRISMA 2020 / PRISMA-ScR Flow Diagram (100% publication-clean)
# ---------------------------------------------------------------------------
def make_fig1(S):
    fig, ax = plt.subplots(figsize=(10.5, 7.25))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    stages = [
        (0.008, 0.795, 0.032, 0.188, "IDENTIFICATION", PAL["navy"]),
        (0.008, 0.555, 0.032, 0.205, "SCREENING &\nRETRIEVAL", "#2E6F9E"),
        (0.008, 0.320, 0.032, 0.198, "ELIGIBILITY", PAL["teal"]),
        (0.008, 0.018, 0.032, 0.268, "INCLUDED\nSTRATA", PAL["coral"]),
    ]
    for x, y, w, h, lbl, col in stages:
        p = mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.002,rounding_size=0.007",
                                    facecolor=col, edgecolor="none", zorder=2)
        ax.add_patch(p)
        ax.text(x + w / 2, y + h / 2, lbl, rotation=90, ha="center", va="center",
                color="white", fontsize=7.0, fontweight="bold", zorder=3)

    # Row 1: Identification
    draw_box(ax, 0.055, 0.800, 0.345, 0.178,
             "Scopus Thematic Search (Q1–Q9; 28 Sep 2026)",
             "• 30,955 database hits across 13 queries\n"
             "• 6,491 retrieved records (602 cross-query duplicates)\n"
             "• 5,889 unique thematic records",
             fc=PAL["ice"], ec=PAL["navy"], title_fs=7.4, body_fs=6.65, align="left",
             title_y_frac=0.83, body_y_frac=0.39, linespacing=1.18)

    draw_box(ax, 0.42, 0.800, 0.285, 0.178,
             "Supplementary & Snowballing",
             "• 5 additional snowballed topic records\n"
             "• 172 supplementary full-text PDFs\n"
             "  (CV transfer, depth, detectors, preprints)",
             fc=PAL["cream"], ec=PAL["amber"], title_fs=7.4, body_fs=6.65, align="left",
             title_y_frac=0.83, body_y_frac=0.39, linespacing=1.18)

    draw_box(ax, 0.725, 0.800, 0.262, 0.178,
             "Methodology Search (MA1–MA7)",
             "• 7,433 database hits → 637 retrieved\n"
             "• 622 unique methodological records\n"
             "• 20 methodology-only PDFs (+34 overlap)",
             fc=PAL["lightgrey"], ec=PAL["slate"], title_fs=7.4, body_fs=6.65, align="left",
             title_y_frac=0.83, body_y_frac=0.39, linespacing=1.18)

    # Row 2: Screening & Retrieval
    draw_box(ax, 0.055, 0.560, 0.515, 0.195,
             "Title/Abstract Screening & Full-Text Archive Assembly",
             "• 5,894 thematic records screened alongside snowballing & methodology harvests\n"
             "• 1,211 full-text PDFs retrieved and converted to verified plain text\n"
             "• 7 exact in-archive DOI duplicates removed prior to eligibility screening\n"
             "→ 1,204 unique full-text documents assessed for eligibility",
             fc="#FFFFFF", ec=PAL["blue"], title_fs=7.5, body_fs=6.7, align="left",
             title_y_frac=0.86, body_y_frac=0.40, linespacing=1.16)

    draw_box(ax, 0.615, 0.560, 0.372, 0.195,
             "Excluded Pre-Full-Text & Unretrieved Reports",
             "• 4,870 Scopus thematic records excluded at title/abstract\n"
             "  or outside full-text retrieval scope\n"
             "• 12 sought reports not retrieved (paywall or server\n"
             "  error; author requests dispatched 24 Nov 2026)",
             fc=PAL["rose"], ec=PAL["crimson"], title_fs=7.3, body_fs=6.55, align="left",
             title_y_frac=0.86, body_y_frac=0.40, linespacing=1.16)

    arrow(ax, 0.228, 0.798, 0.228, 0.759)
    arrow(ax, 0.562, 0.798, 0.43, 0.759)
    arrow(ax, 0.856, 0.798, 0.52, 0.759)
    arrow(ax, 0.573, 0.658, 0.612, 0.658)

    # Row 3: Eligibility
    draw_box(ax, 0.055, 0.325, 0.515, 0.188,
             "Full-Text Eligibility Assessment & Stratum Assignment",
             "• 1,204 unique full-text articles audited across 4 thematic work packages\n"
             "• Evaluated against cumulative inclusion criteria (IC1–IC5) & harmonised\n"
             "→ 1,116 documents retained across primary, benchmark, review & CV strata",
             fc=PAL["mint"], ec=PAL["teal"], title_fs=7.5, body_fs=6.7, align="left",
             title_y_frac=0.84, body_y_frac=0.40, linespacing=1.18)

    draw_box(ax, 0.615, 0.325, 0.372, 0.188,
             "Full-Text Excluded (n = 88; +7 Duplicates = 95)",
             "• Non-fruit or non-agricultural domain: 29\n"
             "• Out-of-scope task (not counting, FFB, or 3D): 12\n"
             "• Non-English full text (Chinese, Thai, etc.): 44\n"
             "• Conceptual or software-only (no evaluation): 3",
             fc=PAL["rose"], ec=PAL["crimson"], title_fs=7.3, body_fs=6.55, align="left",
             title_y_frac=0.85, body_y_frac=0.39, linespacing=1.15)

    arrow(ax, 0.312, 0.558, 0.312, 0.517)
    arrow(ax, 0.573, 0.419, 0.612, 0.419)

    # Row 4: Included Strata (generous vertical height for 6 crisp lines)
    draw_box(ax, 0.055, 0.020, 0.455, 0.264,
             "Primary Empirical Studies (n = 726) & Benchmarks (n = 15)",
             "• Core fruit-counting studies: n = 461\n"
             "   – 196 multi-view/tracking (I1–I4); 112 multi-class (C1–C4)\n"
             "   – 42 multi-view × multi-class; 40 cross-side; 10 oil palm\n"
             "• Non-counting oil palm FFB baseline (RQ4): n = 157\n"
             "• Auxiliary 3D orchard localisation (non-counting): n = 108\n"
             "• Peer-reviewed public benchmark datasets: n = 15",
             fc="#FFF6F0", ec=PAL["coral"], lw=1.3, title_fs=7.35, body_fs=6.45, align="left",
             title_y_frac=0.90, body_y_frac=0.42, linespacing=1.14)

    draw_box(ax, 0.530, 0.020, 0.457, 0.264,
             "Contextual, Review & CV Transfer Corpora (n = 375)",
             "• Prior agricultural reviews & surveys: n = 116\n"
             "   – Coverage audit: 0/116 central on cross-view ID or class-wise\n"
             "• General computer vision surveys: n = 51\n"
             "• Foundational CV transfer methods (RQ5): n = 194\n"
             "   – Depth/RGB-D 87, Detectors 53, MOT/Re-ID 22, 3D/SLAM 19\n"
             "• Review methodology & PRISMA standards: n = 14",
             fc=PAL["ice"], ec=PAL["navy"], lw=1.15, title_fs=7.35, body_fs=6.45, align="left",
             title_y_frac=0.90, body_y_frac=0.42, linespacing=1.14)

    arrow(ax, 0.24, 0.323, 0.24, 0.288)
    arrow(ax, 0.47, 0.323, 0.72, 0.288)

    save_fig(fig, "fig1_prisma_flow")


# ---------------------------------------------------------------------------
# FIG 2: Temporal Trends + Crop Stratification
# ---------------------------------------------------------------------------
def make_fig2(S):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 3.7), gridspec_kw={"width_ratios": [1.15, 1.0]})

    years = [str(y) for y in range(2012, 2027)]
    y_id = S["P1_crosstabs"]["year_x_identity"]
    bottoms = np.zeros(len(years))
    x = np.arange(len(years))
    for pid in ID_ORDER:
        vals = np.array([y_id.get(y, {}).get(pid, 0) for y in years], dtype=float)
        ax1.bar(x, vals, bottom=bottoms, width=0.72, label=ID_ONELINE[pid],
                color=ID_COLORS[pid], edgecolor="white", linewidth=0.35, zorder=3)
        bottoms += vals

    for i, tot in enumerate(bottoms):
        if tot > 0:
            ax1.text(i, tot + 1.6, f"{int(tot)}", ha="center", va="bottom", fontsize=7.0, color="#243B53")

    ax1.set_xticks(x)
    ax1.set_xticklabels([y[2:] if y != "2026" else "26*" for y in years], fontsize=7.5)
    ax1.set_xlabel("Publication year (2012–2026; *through Sep 2026)")
    ax1.set_ylabel("Number of fruit-counting studies")
    ax1.set_ylim(0, 114)
    ax1.grid(axis="y", zorder=0)
    ax1.set_title("(a) Counting studies by year & identity paradigm (n = 461)", loc="left", fontsize=8.6, pad=8)
    ax1.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#D9DDE2", fontsize=6.7)

    crop_role = S["primary_all_crosstabs"]["crop_x_role"]
    crop_totals = []
    for c, d in crop_role.items():
        if c in {"other_fruit", "multi_crop"}:
            continue
        tot = d.get("P1_COUNTING", 0) + d.get("P2_OIL_PALM_FFB_NONCOUNT", 0) + d.get("P3_ORCHARD_3D_LOC_NONCOUNT", 0)
        crop_totals.append((tot, c, d.get("P1_COUNTING", 0), d.get("P2_OIL_PALM_FFB_NONCOUNT", 0), d.get("P3_ORCHARD_3D_LOC_NONCOUNT", 0)))
    crop_totals.sort(reverse=True)
    top = crop_totals[:11][::-1]

    labels = [c.replace("_", " ").title().replace("Ffb", "FFB") for _, c, _, _, _ in top]
    p1v = np.array([x[2] for x in top])
    p2v = np.array([x[3] for x in top])
    p3v = np.array([x[4] for x in top])
    y_pos = np.arange(len(top))

    ax2.barh(y_pos, p1v, height=0.68, color=PAL["navy"], label="Fruit counting (n = 461)", zorder=3)
    ax2.barh(y_pos, p3v, left=p1v, height=0.68, color=PAL["teal"], label="3D orchard localisation (n = 108)", zorder=3)
    ax2.barh(y_pos, p2v, left=p1v + p3v, height=0.68, color=PAL["coral"], label="Oil palm non-counting (n = 157)", zorder=3)

    for i, (tot, c, a, b, d) in enumerate(top):
        extra = f" ({a} counting)" if c == "oil_palm_ffb" else ""
        ax2.text(tot + 2.5, i, f"{tot}{extra}", va="center", ha="left", fontsize=7.1,
                 fontweight="bold" if c == "oil_palm_ffb" else "normal",
                 color=PAL["crimson"] if c == "oil_palm_ffb" else "#243B53")

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels, fontsize=7.5)
    ax2.set_xlabel("Primary empirical studies (n)")
    ax2.set_xlim(0, 232)
    ax2.grid(axis="x", zorder=0)
    ax2.set_title("(b) Top single crops across primary strata", loc="left", fontsize=8.6, pad=8)
    ax2.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#D9DDE2", fontsize=6.6)

    fig.tight_layout(w_pad=2.1)
    save_fig(fig, "fig2_temporal_crop_landscape")


# ---------------------------------------------------------------------------
# FIG 3: Centerpiece Systematic Map (Bubble Matrix)
# ---------------------------------------------------------------------------
def make_fig3(S):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.65), gridspec_kw={"width_ratios": [1.05, 1.0]})

    mat = np.zeros((len(ID_ORDER), len(CLASS_ORDER)), dtype=int)
    ixc = S["P1_crosstabs"]["identity_x_class"]
    for i, pid in enumerate(ID_ORDER):
        for j, cid in enumerate(CLASS_ORDER):
            mat[i, j] = ixc.get(pid, {}).get(cid, 0)

    rect = mpatches.Rectangle((0.5, 1.5), 4.0, 4.0, facecolor="#FFF3EC", edgecolor=PAL["coral"],
                              linewidth=1.4, linestyle="--", zorder=1)
    ax1.add_patch(rect)

    for i in range(len(ID_ORDER)):
        for j in range(len(CLASS_ORDER)):
            val = mat[i, j]
            if val > 0:
                size = 68 + 18.0 * np.sqrt(val) * 3.8
                in_target = (i >= 2 and j >= 1)
                col = PAL["coral"] if in_target else (PAL["navy"] if i >= 2 else "#7B8794")
                ax1.scatter(j, i, s=size, color=col, alpha=0.90, edgecolors="white", linewidth=0.9, zorder=3)
                ax1.text(j, i, str(val), ha="center", va="center",
                         fontsize=7.6 if val >= 6 else 7.2, fontweight="bold",
                         color="white" if val >= 4 else "#102A43", zorder=4)
            else:
                ax1.text(j, i, "0", ha="center", va="center", fontsize=7.0, color="#B0BEC5", zorder=2)

    ax1.set_xticks(range(len(CLASS_ORDER)))
    ax1.set_xticklabels([CLASS_SHORT[c] for c in CLASS_ORDER], fontsize=7.3)
    ax1.set_yticks(range(len(ID_ORDER)))
    ax1.set_yticklabels([ID_SHORT[p] for p in ID_ORDER], fontsize=7.3)
    ax1.set_xlim(-0.55, len(CLASS_ORDER) - 0.45)
    ax1.set_ylim(6.38, -0.60)
    ax1.grid(True, color="#E4E7EB", linestyle=":", zorder=0)
    ax1.set_title("(a) Identity paradigm × class granularity (n = 461)", loc="left", fontsize=8.6, pad=8)
    ax1.text(2.5, 5.97, "Multi-view × Class-wise zone: 42/461 (9.1%)  |  14 explicit rules  |  4 cross-side",
             ha="center", va="center", fontsize=6.6, fontweight="bold", color=PAL["crimson"],
             bbox=dict(boxstyle="round,pad=0.28", facecolor="white", edgecolor=PAL["coral"], lw=0.9), zorder=5)

    canopy_order = [
        "trellis_planar_wall",
        "globular_3d_crown",
        "low_row_bush_bed",
        "radial_360_palm_crown",
        "postharvest_tray_conveyor_pile",
    ]
    canopy_lbl = [
        "Planar /\ntrellis",
        "Globular\n3D crown",
        "Low row\n/ bush",
        "Radial 360°\npalm",
        "Post-\nharvest",
    ]
    ixcan = S["P1_crosstabs"]["identity_x_canopy"]
    mat2 = np.zeros((len(ID_ORDER), len(canopy_order)), dtype=int)
    for i, pid in enumerate(ID_ORDER):
        for j, cg in enumerate(canopy_order):
            mat2[i, j] = ixcan.get(pid, {}).get(cg, 0)

    rect2 = mpatches.Rectangle((2.5, -0.5), 1.0, 6.0, facecolor="#FFF3EC", edgecolor=PAL["coral"],
                               linewidth=1.3, linestyle="--", zorder=1)
    ax2.add_patch(rect2)

    for i in range(len(ID_ORDER)):
        for j in range(len(canopy_order)):
            val = mat2[i, j]
            if val > 0:
                size = 68 + 18.0 * np.sqrt(val) * 3.8
                col = PAL["coral"] if j == 3 else (PAL["teal"] if i >= 2 else "#7B8794")
                ax2.scatter(j, i, s=size, color=col, alpha=0.90, edgecolors="white", linewidth=0.9, zorder=3)
                ax2.text(j, i, str(val), ha="center", va="center",
                         fontsize=7.6 if val >= 6 else 7.2, fontweight="bold",
                         color="white" if val >= 4 else "#102A43", zorder=4)
            else:
                ax2.text(j, i, "0", ha="center", va="center", fontsize=7.0, color="#B0BEC5", zorder=2)

    ax2.set_xticks(range(len(canopy_order)))
    ax2.set_xticklabels(canopy_lbl, fontsize=7.3)
    ax2.set_yticks(range(len(ID_ORDER)))
    ax2.set_yticklabels(["" for _ in ID_ORDER])
    ax2.set_xlim(-0.55, len(canopy_order) - 0.45)
    ax2.set_ylim(6.38, -0.60)
    ax2.grid(True, color="#E4E7EB", linestyle=":", zorder=0)
    ax2.set_title("(b) Identity paradigm × canopy architecture (n = 461)", loc="left", fontsize=8.6, pad=8)
    ax2.text(3.0, 5.97, "Radial 360° palm: 0 studies in I2, I3, or I4",
             ha="center", va="center", fontsize=6.6, fontweight="bold", color=PAL["crimson"],
             bbox=dict(boxstyle="round,pad=0.28", facecolor="white", edgecolor=PAL["coral"], lw=0.9), zorder=5)

    fig.tight_layout(w_pad=1.6)
    save_fig(fig, "fig3_systematic_map_bubble")


# ---------------------------------------------------------------------------
# FIG 4: Sensor x Canopy Heatmap + View Geometry & Cross-Side Gap
# ---------------------------------------------------------------------------
def make_fig4(S):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 3.6), gridspec_kw={"width_ratios": [1.05, 1.05]})

    sensors = [
        "rgb_monocular", "rgbd_active_depth", "rgb_stereo_multicam",
        "lidar_plus_rgb", "thermal_or_multispectral_rgb", "monocular_depth_estimated"
    ]
    sensor_lbl = [
        "Monocular RGB", "Active RGB-D", "Stereo / multi-RGB",
        "LiDAR + RGB", "Thermal / multispec.", "Learned MDE (RGB)"
    ]
    canopies = ["trellis_planar_wall", "globular_3d_crown", "low_row_bush_bed", "radial_360_palm_crown", "postharvest_tray_conveyor_pile"]
    canopy_lbl = ["Planar /\ntrellis", "Globular\n3D crown", "Low row\n/ bush", "Radial 360°\npalm", "Post-\nharvest"]
    sxc = S["primary_all_crosstabs"]["sensor_x_canopy_p1_p3"]
    mat = np.zeros((len(sensors), len(canopies)), dtype=int)
    for i, s in enumerate(sensors):
        for j, c in enumerate(canopies):
            mat[i, j] = sxc.get(s, {}).get(c, 0)

    norm_mat = np.log1p(mat)
    ax1.imshow(norm_mat, cmap="YlGnBu", aspect="auto", vmin=0, vmax=np.log1p(170))
    for i in range(len(sensors)):
        for j in range(len(canopies)):
            v = mat[i, j]
            col = "white" if norm_mat[i, j] > 3.0 else "#102A43"
            ax1.text(j, i, str(v), ha="center", va="center", fontsize=8.0,
                     fontweight="bold" if v > 0 else "normal", color=col)

    ax1.set_xticks(range(len(canopies)))
    ax1.set_xticklabels(canopy_lbl, fontsize=7.2)
    ax1.set_yticks(range(len(sensors)))
    ax1.set_yticklabels(sensor_lbl, fontsize=7.5)
    ax1.spines["top"].set_visible(True)
    ax1.spines["right"].set_visible(True)
    ax1.set_title("(a) Sensor × canopy geometry (counting & 3D, n = 569)", loc="left", fontsize=8.5, pad=8)

    with (ANALYSIS / "master_coded_1211.csv").open(encoding="utf-8") as f:
        p1_rows = [r for r in csv.DictReader(f) if r["corpus_role"] == "P1_COUNTING"]

    vg_order = [
        "single_static_frame",
        "single_side_video_sequence",
        "aerial_uav_orthomosaic_or_video",
        "dual_side_row_pass",
        "multi_angle_encirclement",
        "fixed_multi_camera_array",
        "not_applicable_lab",
    ][::-1]
    vg_lbl = {
        "single_static_frame": "Single static frame",
        "single_side_video_sequence": "Single-side video seq.",
        "aerial_uav_orthomosaic_or_video": "Aerial UAV mosaic/video",
        "dual_side_row_pass": "Dual-side row pass",
        "multi_angle_encirclement": "Multi-angle / 360° orbit",
        "fixed_multi_camera_array": "Fixed multi-camera rig",
        "not_applicable_lab": "Lab / conveyor station",
    }
    cs_yes = np.array([sum(1 for r in p1_rows if r["view_geometry"] == v and r["cross_side_reconciliation"] == "yes") for v in vg_order])
    cs_no = np.array([sum(1 for r in p1_rows if r["view_geometry"] == v and r["cross_side_reconciliation"] != "yes") for v in vg_order])
    y = np.arange(len(vg_order))

    ax2.barh(y, cs_yes, height=0.62, color=PAL["coral"], label="Explicit cross-side / 360° ID (n = 40)", zorder=3)
    ax2.barh(y, cs_no, left=cs_yes, height=0.62, color=PAL["sky"], label="No cross-side reconciliation (n = 421)", zorder=3)
    for i, (yy, nn) in enumerate(zip(cs_yes, cs_no)):
        tot = yy + nn
        extra = f" ({yy} reconciled)" if yy > 0 else ""
        ax2.text(tot + 3.5, i, f"{tot}{extra}", va="center", ha="left", fontsize=7.1, color="#102A43")

    ax2.set_yticks(y)
    ax2.set_yticklabels([vg_lbl[v] for v in vg_order], fontsize=7.5)
    ax2.set_xlabel("Number of fruit-counting studies (n = 461)")
    ax2.set_xlim(0, 272)
    ax2.grid(axis="x", zorder=0)
    ax2.set_title("(b) View geometry & cross-side reconciliation gap", loc="left", fontsize=8.5, pad=8)
    ax2.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#D9DDE2", fontsize=6.7)

    fig.tight_layout(w_pad=2.0)
    save_fig(fig, "fig4_view_sensor_canopy")


# ---------------------------------------------------------------------------
# FIG 5: Identity-Class Coupling Crisis + Engaging Visual Fruit Mechanism
# ---------------------------------------------------------------------------
def draw_fruit_glyph(ax, cx, cy, r_x, r_y, sunlit=True):
    """Draw a stylized semi-ripe fruit with lighting/shadow cues & detection bbox."""
    # Dashed detection bounding box
    bbox_col = PAL["amber"] if sunlit else PAL["teal"]
    rect = mpatches.Rectangle((cx - r_x * 1.45, cy - r_y * 1.38), r_x * 2.9, r_y * 2.76,
                              facecolor="none", edgecolor=bbox_col, lw=1.0, ls="--", zorder=4)
    ax.add_patch(rect)
    # Main fruit body
    body_col = "#D94E41" if sunlit else "#5B9A68"
    fruit = mpatches.Ellipse((cx, cy), r_x * 2.0, r_y * 2.0, facecolor=body_col,
                             edgecolor="#243B53", lw=0.75, zorder=5)
    ax.add_patch(fruit)
    # Two-tone half showing transitional ripeness / shadow
    if sunlit:
        # Sunlit specular highlight + small sun rays
        hl = mpatches.Ellipse((cx - r_x * 0.35, cy + r_y * 0.30), r_x * 0.55, r_y * 0.45,
                              facecolor="#FDE2B8", edgecolor="none", alpha=0.85, zorder=6)
        ax.add_patch(hl)
        # Small sun circle top-left
        sun = mpatches.Circle((cx - r_x * 1.25, cy + r_y * 1.2), r_x * 0.28,
                              facecolor=PAL["amber"], edgecolor="none", zorder=7)
        ax.add_patch(sun)
    else:
        # Shaded diagonal leaf casting shadow over half of the same fruit
        shadow = mpatches.Wedge((cx, cy), r_x * 0.98, 220, 40, facecolor="#2F5D50",
                                edgecolor="none", alpha=0.55, zorder=6)
        ax.add_patch(shadow)
        leaf = mpatches.Ellipse((cx + r_x * 0.95, cy + r_y * 0.95), r_x * 1.05, r_y * 0.55,
                                angle=-32, facecolor="#2A9D8F", edgecolor="#1B4965", lw=0.6, zorder=7)
        ax.add_patch(leaf)
    # Stem
    ax.plot([cx, cx], [cy + r_y * 0.95, cy + r_y * 1.28], color="#3B5249", lw=1.1, zorder=6)


def make_fig5(S):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.15), gridspec_kw={"width_ratios": [0.92, 1.52]})

    strat_counts = S["P1_multiview_and_classwise"]["mv_mc_consistency_strategy"]
    order = [
        ("unspecified_multiview_multiclass", "Unspecified rule\n(silent label drift)", PAL["crimson"]),
        ("joint_multiview_3d_class_fusion", "Joint 3D semantic\n/ multi-view fusion", PAL["teal"]),
        ("identity_first_vote_or_prob_fusion", "Identity-first track\n+ vote / prob. fusion", PAL["navy"]),
        ("best_view_or_keyframe_classification", "Best-view / line-\ncrossing keyframe", PAL["blue"]),
        ("class_first_independent_tracks", "Class-first separate\nper-class tracks", PAL["amber"]),
    ][::-1]

    vals = [strat_counts.get(k, 0) for k, _, _ in order]
    lbls = [l for _, l, _ in order]
    cols = [c for _, _, c in order]
    y = np.arange(len(order))

    ax1.barh(y, vals, height=0.60, color=cols, edgecolor="white", zorder=3)
    for i, v in enumerate(vals):
        pct = 100.0 * v / 42.0
        ax1.text(v + 0.7, i, f"{v} ({pct:.1f}%)", va="center", ha="left",
                 fontsize=7.4, fontweight="bold" if v == 28 else "normal", color="#102A43")

    ax1.set_yticks(y)
    ax1.set_yticklabels(lbls, fontsize=7.3)
    ax1.set_xlabel("Multi-view × multi-class studies (n = 42)")
    ax1.set_xlim(0, 39.5)
    ax1.grid(axis="x", zorder=0)
    ax1.set_title("(a) Class-consistency rules (42/461 counting studies)", loc="left", fontsize=8.4, pad=8)

    # Panel (b): Visual illustration + architectural contrast
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.axis("off")
    ax2.set_title("(b) Class-switching double counts vs. identity-first multi-view fusion", loc="left", fontsize=8.4, pad=8)

    # Top card: Failure mode with visual fruit glyphs
    bg1 = mpatches.FancyBboxPatch((0.01, 0.535), 0.98, 0.44, boxstyle="round,pad=0.006,rounding_size=0.02",
                                  facecolor="#FFF6F6", edgecolor=PAL["crimson"], lw=1.05, zorder=1)
    ax2.add_patch(bg1)
    ax2.text(0.03, 0.935, "Failure Mode: Class-First Independent Tracking",
             fontsize=7.7, fontweight="bold", color=PAL["crimson"], va="center", zorder=3)

    # Sunlit view box + fruit icon
    draw_box(ax2, 0.028, 0.575, 0.27, 0.315, "", fc="#FFFFFF", ec=PAL["amber"], lw=0.95)
    ax2.text(0.163, 0.855, r"View $t$ (Sunlit)", ha="center", va="center", fontsize=7.0, fontweight="bold", color="#102A43", zorder=5)
    draw_fruit_glyph(ax2, 0.088, 0.705, 0.024, 0.044, sunlit=True)
    ax2.text(0.205, 0.715, "Predicted:\nRipe\n" + r"($p = 0.61$)", ha="center", va="center", fontsize=6.4, color="#243B53", linespacing=1.22, zorder=5)

    # Shaded view box + fruit icon
    draw_box(ax2, 0.335, 0.575, 0.275, 0.315, "", fc="#FFFFFF", ec=PAL["teal"], lw=0.95)
    ax2.text(0.472, 0.855, r"View $t+\Delta$ (Shaded)", ha="center", va="center", fontsize=7.0, fontweight="bold", color="#102A43", zorder=5)
    draw_fruit_glyph(ax2, 0.395, 0.705, 0.024, 0.044, sunlit=False)
    ax2.text(0.518, 0.715, "Predicted:\nUnripe\n" + r"($p = 0.58$)", ha="center", va="center", fontsize=6.4, color="#243B53", linespacing=1.22, zorder=5)

    # Fragmented result card
    draw_box(ax2, 0.650, 0.575, 0.322, 0.315,
             "Fragmented Track Pools",
             "ID #1 (Ripe) + ID #2 (Unripe)\n→ 2 counts for 1 physical fruit\n(Kirk et al., 2021: MAPE 21%)",
             fc=PAL["rose"], ec=PAL["crimson"], title_fs=7.0, body_fs=6.4, title_y_frac=0.81, body_y_frac=0.35)
    arrow(ax2, 0.302, 0.732, 0.332, 0.732, color=PAL["crimson"])
    arrow(ax2, 0.614, 0.732, 0.646, 0.732, color=PAL["crimson"])

    # Bottom card: Recommended pipeline
    bg2 = mpatches.FancyBboxPatch((0.01, 0.025), 0.98, 0.455, boxstyle="round,pad=0.006,rounding_size=0.02",
                                  facecolor="#F0FAF7", edgecolor=PAL["teal"], lw=1.05, zorder=1)
    ax2.add_patch(bg2)
    ax2.text(0.03, 0.440, "Recommended: Identity-First Association + Calibrated Class Fusion",
             fontsize=7.7, fontweight="bold", color="#115E59", va="center", zorder=3)
    draw_box(ax2, 0.028, 0.068, 0.27, 0.320,
             "Multi-View Observations",
             r"Logits $\{p(c\mid v_1),\dots,p(c\mid v_k)\}$" + "\n" + r"+ quality weights $w_v$" + "\n(occlusion, blur, lighting)",
             fc="#FFFFFF", ec=PAL["navy"], title_fs=6.9, body_fs=6.3, title_y_frac=0.81, body_y_frac=0.36)
    draw_box(ax2, 0.335, 0.068, 0.275, 0.320,
             "Class-Agnostic ID",
             "3D reg. / Re-ID / graph\nmatching across all views\n→ 1 persistent fruit ID",
             fc=PAL["ice"], ec=PAL["blue"], title_fs=6.9, body_fs=6.3, title_y_frac=0.81, body_y_frac=0.36)
    draw_box(ax2, 0.650, 0.068, 0.322, 0.320,
             "Calibrated Multi-View Fusion",
             r"$P(c\mid \mathcal{I}) \propto \prod_{v} p_{\mathrm{cal}}(c\mid v)^{w_v}$" + "\n→ 1 unique fruit, 1 class\n(Kirk et al., 2021: MAPE 3%)",
             fc=PAL["mint"], ec=PAL["teal"], title_fs=6.9, body_fs=6.3, title_y_frac=0.82, body_y_frac=0.35)
    arrow(ax2, 0.302, 0.228, 0.332, 0.228, color=PAL["teal"])
    arrow(ax2, 0.614, 0.228, 0.646, 0.228, color=PAL["teal"])

    fig.tight_layout(w_pad=1.6)
    save_fig(fig, "fig5_class_consistency_gap")


# ---------------------------------------------------------------------------
# FIG 6: Validation Rigor & Representative KPI Landscape
# ---------------------------------------------------------------------------
def make_fig6(S):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 3.9), gridspec_kw={"width_ratios": [1.02, 1.15]})

    gt = S["P1_distributions"]["ground_truth_type"]
    val = S["P1_distributions"]["validation_setting"]
    pub = S["P1_distributions"]["dataset_public"]

    cats = ["Public dataset\nreleased", "Validation\nscope", "Ground-truth\nprotocol"]
    y = np.arange(3)
    gt_img = gt.get("image_or_video_annotation_only", 0)
    gt_both = gt.get("both_image_and_physical_count", 0)
    gt_phys = gt.get("harvest_or_physical_tree_count", 0)
    gt_oth = gt.get("3d_position_or_lab_gt", 0) + gt.get("not_reported", 0)

    v_multi = val.get("field_multi_site_or_multi_season", 0)
    v_single = val.get("field_single_site", 0)
    v_gh = val.get("greenhouse_real", 0)
    v_other = 461 - (v_multi + v_single + v_gh)

    d_yes = pub.get("yes", 0)
    d_no = pub.get("no", 0)

    def stacked_row(yi, segs):
        left = 0.0
        for count, label, col, txt_col, fs in segs:
            pct = 100.0 * count / 461.0
            ax1.barh(yi, pct, left=left, height=0.52, color=col, edgecolor="white", linewidth=0.9, zorder=3)
            if pct >= 11.0:
                ax1.text(left + pct / 2, yi, f"{label}\n{count} ({pct:.0f}%)",
                         ha="center", va="center", fontsize=fs, color=txt_col, fontweight="bold", zorder=4)
            left += pct

    stacked_row(2, [
        (gt_phys, "Physical\nGT", PAL["teal"], "white", 6.1),
        (gt_both, "Both img\n& phys.", PAL["blue"], "white", 6.4),
        (gt_img, "Image/video annotation only", PAL["coral"], "white", 6.6),
        (gt_oth, "", "#CBD2D9", "#102A43", 5.8),
    ])
    stacked_row(1, [
        (v_multi, "Multi-\nsite", PAL["teal"], "white", 6.0),
        (v_single, "Single-site field", PAL["amber"], "#102A43", 6.7),
        (v_gh, "GH", PAL["sky"], "#102A43", 6.0),
        (v_other, "Other", "#CBD2D9", "#102A43", 6.0),
    ])
    stacked_row(0, [
        (d_yes, "Public", PAL["navy"], "white", 6.1),
        (d_no, "Private / unreleased dataset", "#9AA5B1", "white", 6.8),
    ])

    ax1.set_yticks(y)
    ax1.set_yticklabels(cats, fontsize=7.5)
    ax1.set_xlabel("Share of fruit-counting studies (%, n = 461)")
    ax1.set_xlim(0, 100)
    ax1.grid(axis="x", zorder=0)
    ax1.set_title("(a) Evaluation rigour & open-science profile", loc="left", fontsize=8.6, pad=8)

    pts = S["kpi_points"]
    par_short = ["I0", "I5", "I1", "I2", "I3", "I4"]
    rng = np.random.default_rng(42)

    img_x, img_y = [], []
    phys_x, phys_y = [], []
    xtick_lbls = []
    medians = []
    for idx, pid in enumerate(ID_ORDER):
        vals_all = []
        for p in pts:
            if p["identity_paradigm"] == pid and p["r2_best"] is not None:
                vals_all.append(p["r2_best"])
                jx = idx + rng.uniform(-0.18, 0.18)
                if p["ground_truth_type"] in {"harvest_or_physical_tree_count", "both_image_and_physical_count"}:
                    phys_x.append(jx)
                    phys_y.append(p["r2_best"])
                else:
                    img_x.append(jx)
                    img_y.append(p["r2_best"])
        med = float(np.median(vals_all)) if vals_all else np.nan
        medians.append((idx, med))
        xtick_lbls.append(f"{par_short[idx]}\n(n={len(vals_all)},\n{med:.2f})")

    ax2.scatter(img_x, img_y, s=30, color=PAL["coral"], alpha=0.84, edgecolors="white", linewidth=0.45,
                label=f"Image-annotation GT only (n = {len(img_x)})", zorder=3)
    ax2.scatter(phys_x, phys_y, s=34, marker="^", color=PAL["navy"], alpha=0.90, edgecolors="white", linewidth=0.45,
                label=f"Includes physical/harvest GT (n = {len(phys_x)})", zorder=4)
    ax2.scatter([0.12], [0.157], s=38, marker="D", color=PAL["crimson"], edgecolors="white", linewidth=0.5, zorder=5)

    for idx, med in medians:
        if not np.isnan(med):
            ax2.plot([idx - 0.28, idx + 0.28], [med, med], color="#102A43", lw=2.0, zorder=5)

    ax2.annotate("GT gap exemplar (Devanna et al., 2023):\n" + r"$R^2 = 0.67$ visual → $0.16$ physical harvest",
                 xy=(0.15, 0.165), xytext=(1.50, 0.31),
                 fontsize=6.6, color=PAL["crimson"],
                 bbox=dict(boxstyle="round,pad=0.28", facecolor="#FFF6F6", edgecolor=PAL["crimson"], lw=0.8),
                 arrowprops=dict(arrowstyle="->", color=PAL["crimson"], lw=1.0), zorder=6)

    ax2.set_xticks(range(len(ID_ORDER)))
    ax2.set_xticklabels(xtick_lbls, fontsize=6.9)
    ax2.set_xlabel(r"Cross-view identity paradigm (count $n$, median $R^2$)")
    ax2.set_ylabel(r"Reported counting $R^2$")
    ax2.set_ylim(0.08, 1.06)
    ax2.grid(axis="y", zorder=0)
    ax2.set_title(r"(b) Reported counting $R^2$ across paradigms & GT (n = 76)", loc="left", fontsize=8.6, pad=8)
    ax2.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#D9DDE2", fontsize=6.6)

    fig.tight_layout(w_pad=2.0)
    save_fig(fig, "fig6_validation_kpi_landscape")


# ---------------------------------------------------------------------------
# FIG 7: Oil Palm FFB Stress Test
# ---------------------------------------------------------------------------
def make_fig7(S):
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(10.5, 3.65), gridspec_kw={"width_ratios": [1.02, 1.32, 1.05]})
    op = S["oil_palm_stress_test"]

    cats = ["Post-harvest\n(ramp/mill/lab)", "Standing 360°\npalm crown", "Mixed /\nunspecified", "Ground loose\nfruitlets"]
    vals = [
        op["canopy_geometry"].get("postharvest_tray_conveyor_pile", 0),
        op["canopy_geometry"].get("radial_360_palm_crown", 0),
        op["canopy_geometry"].get("mixed_or_unspecified", 0),
        op["canopy_geometry"].get("low_row_bush_bed", 0),
    ]
    cols = [PAL["slate"], PAL["coral"], PAL["sky"], PAL["amber"]]
    y = np.arange(len(cats))[::-1]
    ax1.barh(y, vals, height=0.58, color=cols, zorder=3)
    for yi, v in zip(y, vals):
        pct = 100.0 * v / op["total_oil_palm_primary"]
        ax1.text(v + 2.2, yi, f"{v} ({pct:.1f}%)", va="center", ha="left", fontsize=7.1, color="#102A43")
    ax1.set_yticks(y)
    ax1.set_yticklabels(cats, fontsize=7.3)
    ax1.set_xlabel("Oil palm primary studies (n = 167)")
    ax1.set_xlim(0, 150)
    ax1.grid(axis="x", zorder=0)
    ax1.set_title("(a) Imaging context", loc="left", fontsize=8.6, pad=8)

    metrics = ["Counting\noutput", "Multi-view\nidentity", "Cross-side\n/ 360°", "Multi-class\ninventory", "Public\ndata"]
    op_pcts = [
        100.0 * op["oil_palm_P1_counting"] / op["total_oil_palm_primary"],
        100.0 * (op["identity_paradigm"].get("I1_2d_motion_tracking", 0) + op["identity_paradigm"].get("I3_3d_geometric_registration", 0)) / op["total_oil_palm_primary"],
        0.0,
        100.0 * (op["total_oil_palm_primary"] - op["class_granularity"].get("C0_single_class_aggregate", 0)) / op["total_oil_palm_primary"],
        100.0 * op["dataset_public"].get("yes", 0) / op["total_oil_palm_primary"],
    ]
    with (ANALYSIS / "master_coded_1211.csv").open(encoding="utf-8") as f:
        non_palm = [r for r in csv.DictReader(f) if r["corpus_role"] == "P1_COUNTING" and r["crop"] != "oil_palm_ffb"]
    np_pub_pct = 100.0 * sum(1 for r in non_palm if r["dataset_public"] == "yes") / len(non_palm)
    np_pcts = [100.0, op["non_palm_P1_multiview_pct"], op["non_palm_P1_cross_side_pct"], op["non_palm_P1_multiclass_pct"], np_pub_pct]

    x = np.arange(len(metrics))
    w = 0.35
    ax2.bar(x - w / 2 - 0.02, np_pcts, width=w, color=PAL["navy"], label="Non-palm counting (n = 451)", zorder=3)
    ax2.bar(x + w / 2 + 0.02, op_pcts, width=w, color=PAL["coral"], label="Oil palm primary (n = 167)", zorder=3)
    for xi, (a, b) in enumerate(zip(np_pcts, op_pcts)):
        ax2.text(xi - w / 2 - 0.02, a + 1.8, f"{a:.0f}%", ha="center", va="bottom", fontsize=6.4, color=PAL["navy"])
        ax2.text(xi + w / 2 + 0.04, b + 1.8, f"{b:.1f}%" if b < 10 else f"{b:.0f}%", ha="center", va="bottom",
                 fontsize=6.4, fontweight="bold" if b == 0 else "normal", color=PAL["crimson"])

    ax2.set_xticks(x)
    ax2.set_xticklabels(metrics, fontsize=6.9)
    ax2.set_ylabel("Share of studies (%)")
    ax2.set_ylim(0, 118)
    ax2.grid(axis="y", zorder=0)
    ax2.set_title("(b) Capability inversion vs. other crops", loc="left", fontsize=8.6, pad=8)
    ax2.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#D9DDE2", fontsize=6.4)

    cls_keys = ["0", "1", "2", "3", "4", "5", "6", "7"]
    cls_lbls = ["NR/\ncont.", "1", "2", "3", "4*", "5", "6", "7"]
    cls_vals = [op["num_fruit_classes"].get(k, 0) for k in cls_keys]
    cols3 = [PAL["slate"] if k in {"0", "1"} else (PAL["coral"] if k == "4" else PAL["teal"]) for k in cls_keys]
    x3 = np.arange(len(cls_keys))
    ax3.bar(x3, cls_vals, width=0.66, color=cols3, zorder=3)
    for xi, v in enumerate(cls_vals):
        ax3.text(xi, v + 0.9, str(v), ha="center", va="bottom", fontsize=7.1, color="#102A43")
    ax3.set_xticks(x3)
    ax3.set_xticklabels(cls_lbls, fontsize=7.3)
    ax3.set_xlabel("Maturity classes (*4 = MPOB / BBC B1–B4)")
    ax3.set_ylabel("Oil palm studies (n)")
    ax3.set_ylim(0, 44)
    ax3.grid(axis="y", zorder=0)
    ax3.set_title("(c) Ripeness taxonomy fragmentation", loc="left", fontsize=8.6, pad=8)

    fig.tight_layout(w_pad=1.9)
    save_fig(fig, "fig7_oilpalm_stress_test")


# ---------------------------------------------------------------------------
# FIG 8: Unified Six-Layer Design Space (with Canopy Mini-Icons & STIX Math)
# ---------------------------------------------------------------------------
def draw_l1_icon(ax, kind, x0, y0):
    """Draw a tiny, crisp geometric canopy/camera schematic inside each Layer-1 card header."""
    if kind == "video":
        ax.plot([x0 - 0.011, x0 + 0.011], [y0 + 0.006, y0 + 0.006], color=PAL["teal"], lw=1.9, solid_capstyle="round", zorder=5)
        for dx in [-0.008, 0.0, 0.008]:
            ax.scatter([x0 + dx], [y0 - 0.005], s=7, color=PAL["navy"], zorder=6)
        ax.annotate("", xy=(x0 + 0.010, y0 - 0.005), xytext=(x0 - 0.010, y0 - 0.005),
                    arrowprops=dict(arrowstyle="->", color=PAL["blue"], lw=0.7), zorder=5)
    elif kind == "orbit":
        trunk = mpatches.Circle((x0, y0), 0.0048, facecolor=PAL["coral"], edgecolor="#102A43", lw=0.5, zorder=6)
        ax.add_patch(trunk)
        orbit = mpatches.Circle((x0, y0), 0.0115, facecolor="none", edgecolor=PAL["navy"], lw=0.7, ls="--", zorder=5)
        ax.add_patch(orbit)
        for ang in np.linspace(0, 2 * np.pi, 8, endpoint=False):
            ax.scatter([x0 + 0.0115 * np.cos(ang)], [y0 + 0.0115 * np.sin(ang)], s=4.5, color=PAL["navy"], zorder=7)
    elif kind == "multicam":
        crown = mpatches.Circle((x0, y0 - 0.005), 0.0052, facecolor=PAL["teal"], edgecolor="#102A43", lw=0.5, zorder=6)
        ax.add_patch(crown)
        for sx in [x0 - 0.010, x0 + 0.010]:
            ax.scatter([sx], [y0 + 0.008], s=8, marker="v", color=PAL["navy"], zorder=7)
            ax.plot([sx, x0], [y0 + 0.006, y0 - 0.004], color=PAL["blue"], lw=0.65, ls=":", zorder=5)


def make_fig8(S):
    fig, ax = plt.subplots(figsize=(10.8, 7.15))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    draw_box(ax, 0.01, 0.922, 0.98, 0.062,
             "Unified Six-Layer Design Space for Cross-View Class-Wise Fruit Inventories (726 Primary Studies + 194 CV Methods)",
             fc=PAL["navy"], ec=PAL["navy"], title_fs=7.9, title_color="white")

    layers = [
        (0.770, "L1  Acquisition &\nView Geometry", PAL["navy"], PAL["ice"], [
            ("Dense Continuous Video", "Single/dual-side row pass (15–60 FPS)\nPlanar trellis & greenhouse rows\n" + r"Small $\Delta\theta$ sustains optical/Kalman MOT"),
            ("Sparse Wide-Baseline Orbit", "4–8 fixed stops (45°–90° around trunk)\n360° palm & globular tree crowns\n" + r"Large $\Delta\theta$ breaks 2D motion trackers"),
            ("Synced Multi-Cam / UAV", "Calibrated stereo/gantry arrays or\nUAV nadir + oblique passes\nKnown baseline or RTK-GNSS pose"),
        ]),
        (0.619, "L2  Perception &\nGeometry Cues", PAL["blue"], "#F0F6FC", [
            ("Instance Detection & Seg.", "YOLOv8–11 / RT-DETR / SAM 2\n" + r"Outputs mask $\mathbf{b}_i$, score $s_i$," + "\n" + r"and calibrated logits $p_{\mathrm{cal}}(c\mid v)$"),
            ("Metric Depth & 3D Cues", "Outdoor ToF / solid-state LiDAR or\nzero-shot metric MDE (Depth Anything\nV2/3, Metric3D, ZoeDepth)"),
            ("View-Quality Signals", "Visible mask fraction, focus sharpness,\nspecular glare / frond-shadow score,\n" + r"camera range & viewing angle $\theta$"),
        ]),
        (0.468, "L3  Class-Agnostic\nCross-View Identity", PAL["teal"], "#EDF8F6", [
            ("Regime A: Dense 2D MOT", "ByteTrack / BoT-SORT / OC-SORT\n+ camera-motion comp. (CMC) &\nforeground depth gating (no far-row)"),
            ("Regime B: Wide-Baseline ID", "Appearance Re-ID (TransReID / DINO)\n+ epipolar / MDE 3D proximity +\ncycle-consistent graph matching"),
            ("Regime C: 3D Volumetric", "SfM / ORB-SLAM3 / iSAM2 factor-graph\nor Semantic 3DGS + 3D clustering\n(reconciles dual-side & 360° crowns)"),
        ]),
        (0.317, "L4  Identity-First\nClass Fusion", PAL["coral"], "#FFF3EC", [
            ("Probabilistic View Fusion", r"$P(c\mid\mathcal{I}) \propto \prod_{v} p_{\mathrm{cal}}(c\mid v)^{w_v}$" + "\nTemperature-calibrated class logits\n" + r"weighted by view quality $w_v$"),
            ("Quality-Gated Keyframe", "Lock class at canonical, least-occluded\nor counting-zone view(s) along a\nverified persistent instance track"),
            ("3D Semantic Representation", "Back-project per-view posteriors onto\nshared 3D fruit centroid, voxel, or\nGaussian ellipsoid instance"),
        ]),
        (0.166, "L5  Calibration &\nInventory Roll-Up", PAL["plum"], "#F5F2F8", [
            ("Per-Class Tree/Block Tally", r"Unique persistent instance sums $\hat{N}_c$" + "\n(e.g., oil palm BBC B1–B4, size tiers,\ncommercial defect / grade buckets)"),
            ("Visibility Bias Calibration", "Adjust unobservable interior fruits via\ncanopy, cultivar & view covariates\n(avoid brittle single-season ratios)"),
            ("Uncertainty Propagation", "Report per-class prediction intervals\ncoupling ID-association ambiguity\nand multi-view class entropy"),
        ]),
        (0.015, "L6  Two-Layer\nEvaluation Protocol", PAL["amber"], "#FDF8E8", [
            ("Layer 6a: Detection & ID", r"$\mathrm{mAP}_{50:95}$, HOTA / IDF1 / IDSW," + "\nand pairwise cross-view match F1\n(e.g., SawitMVC, Fuji-SfM, GrapeMOTS)"),
            ("Layer 6b: Per-Class Counts", "Per-class & macro MAE, RMSE,\nWMAPE, signed bias & confusion vs.\nphysical tree / harvest ground truth"),
            ("Generalisation Standard", "Multi-site, multi-season, cross-cultivar\ntest splits + open dataset, weights,\nand reproducible code release"),
        ]),
    ]

    l1_icons = ["video", "orbit", "multicam"]
    for idx, (y, title, col, bg, cols_spec) in enumerate(layers):
        p = mpatches.FancyBboxPatch((0.01, y), 0.185, 0.128, boxstyle="round,pad=0.003,rounding_size=0.012",
                                    facecolor=col, edgecolor="none", zorder=3)
        ax.add_patch(p)
        ax.text(0.01 + 0.185 / 2, y + 0.128 / 2, title, ha="center", va="center",
                color="white", fontsize=7.4, fontweight="bold", linespacing=1.18, zorder=4)

        xs = [0.214, 0.476, 0.738]
        w = 0.246
        for cidx, (cx, (ctitle, cbody)) in enumerate(zip(xs, cols_spec)):
            if idx == 0:
                # Left-align header title cleanly so top-right icon has plenty of room
                box = mpatches.FancyBboxPatch(
                    (cx, y), w, 0.128,
                    boxstyle="round,pad=0.003,rounding_size=0.012",
                    facecolor=bg, edgecolor=col, linewidth=0.95, zorder=3
                )
                ax.add_patch(box)
                ax.text(cx + 0.012, y + 0.128 * 0.83, ctitle, ha="left", va="center",
                        fontsize=7.0, fontweight="bold", color="#102A43", zorder=4)
                ax.text(cx + w / 2, y + 0.128 * 0.36, cbody, ha="center", va="center",
                        fontsize=6.25, color="#243B53", linespacing=1.10, zorder=4)
                draw_l1_icon(ax, l1_icons[cidx], cx + w - 0.019, y + 0.128 * 0.82)
            else:
                draw_box(ax, cx, y, w, 0.128, ctitle, cbody, fc=bg, ec=col, lw=0.95,
                         title_fs=7.05, body_fs=6.25, title_y_frac=0.85, body_y_frac=0.36,
                         linespacing=1.08)

        if idx < len(layers) - 1:
            for cx in [0.339, 0.601, 0.863]:
                arrow(ax, cx, y - 0.002, cx, y - 0.020, color="#627D98", lw=0.95)

    save_fig(fig, "fig8_design_space_architecture")


def main():
    S = json.loads((ANALYSIS / "stats_summary.json").read_text(encoding="utf-8"))
    make_fig1(S)
    make_fig2(S)
    make_fig3(S)
    make_fig4(S)
    make_fig5(S)
    make_fig6(S)
    make_fig7(S)
    make_fig8(S)
    print("ALL 8 FIGURES REGENERATED CLEANLY WITH CHARIS SIL + STIX.")


if __name__ == "__main__":
    main()
