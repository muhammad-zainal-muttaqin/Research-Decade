#!/usr/bin/env python3
"""Membangun Appendix A (manuscript/sections/appendix_a.tex) secara deterministik
langsung dari analysis/master_coded_1211.jsonl dan scopus/*/counts.csv dengan label
akademik bersih (tanpa kode internal maupun font monospace).
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANALYSIS = ROOT / "analysis"
OUT_TEX = ROOT / "manuscript/sections/appendix_a.tex"

MV_PARADIGMS = {
    "I1_2d_motion_tracking",
    "I2_2d_appearance_reid_tracking",
    "I3_3d_geometric_registration",
    "I4_hybrid_2d3d_or_cross_side",
}

ID_SHORT = {
    "I0_none_single_view": "I0",
    "I1_2d_motion_tracking": "I1",
    "I2_2d_appearance_reid_tracking": "I2",
    "I3_3d_geometric_registration": "I3",
    "I4_hybrid_2d3d_or_cross_side": "I4",
    "I5_density_or_regression_no_id": "I5",
}

CLASS_SHORT = {
    "C0_single_class_aggregate": "C0",
    "C1_ripeness_maturity_classes": "C1",
    "C2_size_weight_grade_classes": "C2",
    "C3_occlusion_defect_or_phenology_classes": "C3",
    "C4_combined_multiattr": "C4",
}

STRAT_SHORT = {
    "unspecified_multiview_multiclass": "Unspecified",
    "joint_multiview_3d_class_fusion": "Joint 3D fusion",
    "identity_first_vote_or_prob_fusion": "ID-first vote/prob.",
    "best_view_or_keyframe_classification": "Best-view/keyframe",
    "class_first_independent_tracks": "Class-first tracks",
    "not_applicable": "N/A",
}

VIEW_SHORT = {
    "single_static_frame": "Static frame",
    "single_side_video_sequence": "1-side video",
    "dual_side_row_pass": "Dual-side pass",
    "multi_angle_encirclement": r"Multi-angle / 360$^\circ$",
    "fixed_multi_camera_array": "Multi-cam array",
    "aerial_uav_orthomosaic_or_video": "UAV mosaic/video",
    "not_applicable_lab": "Lab / conveyor",
}

CANOPY_HUMAN = {
    "radial_360_palm_crown": r"Standing 360$^\circ$ crown",
    "postharvest_tray_conveyor_pile": "Post-harvest / yard",
    "trellis_planar_wall": "Planar trellis",
    "globular_3d_crown": "Globular 3D crown",
    "low_row_bush_bed": "Low row / bush",
    "mixed_or_unspecified": "Mixed / unspecified",
}

SENSOR_HUMAN = {
    "rgb_monocular": "Monocular RGB",
    "rgb_stereo_multicam": "Stereo / multi-RGB",
    "rgbd_active_depth": "Active RGB-D",
    "lidar_plus_rgb": "LiDAR + RGB",
    "thermal_or_multispectral": "Thermal / multispec.",
    "rgb_with_learned_mde": "RGB + learned MDE",
}


def esc(s: str, max_len: int = 80) -> str:
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    if len(s) > max_len:
        s = s[:max_len - 3].rstrip(" ,;:") + "..."
    s = s.replace("\\", "")
    s = s.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")
    s = s.replace("$", r"\$").replace("~", r"\textasciitilde{}").replace("^", r"\textasciicircum{}")
    s = s.replace("<", "$<$").replace(">", "$>$")
    s = s.replace("°", r"$^\circ$").replace("±", r"$\pm$").replace("≤", r"$\le$").replace("≥", r"$\ge$")
    s = s.replace("×", r"$\times$").replace("²", r"$^2$").replace("³", r"$^3$")
    return s


DET_HUMAN = {
    "yolo_family": "YOLO-based detector",
    "two_stage_rcnn_maskrcnn": "Two-stage R-CNN / Mask R-CNN",
    "transformer_detr_vit": "Transformer (DETR / ViT)",
    "seg_unet_deeplab_sam": "Semantic/instance seg.",
    "pointcloud_3d_net": "3D point-cloud network",
    "density_crowd_net": "Density-map network",
    "classical_color_texture_ml": "Classical colour/texture ML",
    "cnn_classifier_only": "CNN classifier",
    "hybrid_custom": "Hybrid custom pipeline",
    "unspecified": "Custom vision pipeline",
}


def pick_kpi(r: dict) -> str:
    parts = []
    for k in ("kpi_counting", "kpi_tracking", "kpi_classification", "kpi_detection"):
        v = (r.get(k) or "").strip()
        if v:
            parts.append(v)
        if len("; ".join(parts)) > 65:
            break
    return esc("; ".join(parts) if parts else "Reported in text", 88)


def main():
    records = [
        json.loads(l)
        for l in (ANALYSIS / "master_coded_1211.jsonl").read_text(encoding="utf-8").splitlines()
        if l.strip()
    ]

    # Table A.1: ALL 42 Multi-View x Multi-Class Counting Studies
    mvmc = [
        r for r in records
        if r["corpus_role"] == "P1_COUNTING"
        and r["identity_paradigm"] in MV_PARADIGMS
        and r["class_granularity"] != "C0_single_class_aggregate"
    ]
    strat_rank = {
        "joint_multiview_3d_class_fusion": 0,
        "identity_first_vote_or_prob_fusion": 1,
        "best_view_or_keyframe_classification": 2,
        "class_first_independent_tracks": 3,
        "unspecified_multiview_multiclass": 4,
    }
    mvmc.sort(key=lambda r: (strat_rank.get(r["class_consistency_strategy"], 9), -(int(r["year"] or 0)), r["berkas"]))

    # Table A.2: ALL 10 Oil Palm Counting studies + non-single-frame / 3D / UAV oil palm studies
    op_p1 = sorted(
        [r for r in records if r["corpus_role"] == "P1_COUNTING" and r.get("crop") == "oil_palm_ffb"],
        key=lambda r: (-(int(r["year"] or 0)), r["berkas"])
    )
    op_p2_special = sorted(
        [
            r for r in records
            if r["corpus_role"] == "P2_OIL_PALM_FFB_NONCOUNT"
            and (
                r["identity_paradigm"] != "I0_none_single_view"
                or r["view_geometry"] in {"single_side_video_sequence", "aerial_uav_orthomosaic_or_video", "multi_angle_encirclement", "fixed_multi_camera_array"}
                or r["sensor_modality"] in {"rgbd_active_depth", "lidar_plus_rgb", "rgb_stereo_multicam"}
            )
        ],
        key=lambda r: (-(int(r["year"] or 0)), r["berkas"])
    )

    lines = [
        r"\section{Detailed coding records and oil palm inventory tables}",
        r"\label{sec:appendix_a}",
        r"",
        r"To keep the main text focused on cross-study synthesis while preserving full auditability of our headline findings, Table~\ref{tab:app_mvmc} documents all 42 primary fruit-counting studies operating at the intersection of cross-view identity (I1--I4) and class-wise granularity (C1--C4), Table~\ref{tab:app_oilpalm} catalogues all 10 oil palm FFB counting studies together with all " + str(len(op_p2_special)) + r" non-counting oil palm studies incorporating video, UAV, stereo, RGB-D, or LiDAR sensing, and Table~\ref{tab:app_queries} archives the Scopus query execution log for reproducibility.",
        r"",
        r"\begin{table*}[p]",
        r"\centering",
        r"\caption{Exhaustive coding record of all 42 primary fruit-counting studies combining cross-view identity (I1--I4) with class-wise inventory granularity (C1--C4), ordered by cross-view class-consistency strategy.}",
        r"\label{tab:app_mvmc}",
        r"\tiny",
        r"\setlength{\tabcolsep}{2.8pt}",
        r"\begin{tabular}{@{}L{2.35cm}L{1.15cm}C{0.5cm}L{1.65cm}C{0.45cm}C{0.85cm}L{1.85cm}L{5.65cm}@{}}",
        r"\toprule",
        r"\textbf{Study} & \textbf{Crop} & \textbf{ID} & \textbf{View Geom.} & \textbf{CS} & \textbf{Class ($K$)} & \textbf{Consistency Rule} & \textbf{Models \& Verbatim KPIs} \\",
        r"\midrule",
    ]
    for r in mvmc:
        crop = esc((r.get("crop") or "").replace("_", " ").title().replace("Ffb", "FFB"), 18)
        id_c = ID_SHORT[r["identity_paradigm"]]
        vg = VIEW_SHORT.get(r["view_geometry"], esc(r["view_geometry"], 18))
        cs = "Yes" if r.get("cross_side_reconciliation") == "yes" else "No"
        k_cls = int(r.get("num_fruit_classes") or 0)
        cls_s = f"{CLASS_SHORT[r['class_granularity']]} ({k_cls if k_cls > 0 else '--'})"
        strat = STRAT_SHORT[r["class_consistency_strategy"]]
        models_raw = (r.get("specific_models") or "").strip()
        models = esc(models_raw if models_raw else DET_HUMAN.get(r.get("detector_family", ""), "Vision pipeline"), 38)
        kpi = pick_kpi(r)
        detail = f"{models}; {kpi}" if models and kpi != "Reported in text" else (kpi if kpi != "Reported in text" else models)
        lines.append(
            f"\\citet{{{r['berkas']}}} & {crop} & {id_c} & {vg} & {cs} & {cls_s} & {strat} & {detail} \\\\"
        )
    lines += [
        r"\bottomrule",
        r"\end{tabular}",
        r"\begin{tablenotes}[flushleft]",
        r"\scriptsize",
        r"\item Abbreviations: CS = explicit cross-side/$360^\circ$ reconciliation; I1--I4 = multi-view identity paradigms; C1--C4 = class-wise granularity levels. Only 14/42 studies specify a cross-view class-consistency rule; 28/42 (66.7\%) are \emph{Unspecified}.",
        r"\end{tablenotes}",
        r"\end{table*}",
        r"",
        r"\begin{table*}[p]",
        r"\centering",
        r"\caption{Complete inventory of all 10 oil palm FFB counting studies and all " + str(len(op_p2_special)) + r" non-counting oil palm empirical studies incorporating video, UAV, stereo, RGB-D, or LiDAR perception.}",
        r"\label{tab:app_oilpalm}",
        r"\tiny",
        r"\setlength{\tabcolsep}{3.0pt}",
        r"\begin{tabular}{@{}L{2.3cm}C{1.05cm}L{1.8cm}L{1.9cm}C{0.45cm}C{0.85cm}L{5.8cm}@{}}",
        r"\toprule",
        r"\textbf{Study} & \textbf{Task} & \textbf{Setting / Canopy} & \textbf{Sensor \& View} & \textbf{ID} & \textbf{Class ($K$)} & \textbf{Scope \& Verbatim KPIs} \\",
        r"\midrule",
        r"\multicolumn{7}{@{}l}{\textit{Part A: All Oil Palm FFB Counting Studies ($n = 10$)}} \\",
    ]
    for r in op_p1:
        can = CANOPY_HUMAN.get(r.get("canopy_geometry") or "", esc((r.get("canopy_geometry") or "").replace("_", " "), 22))
        sens = SENSOR_HUMAN.get(r.get("sensor_modality") or "", esc((r.get("sensor_modality") or "").replace("_", " "), 16)) + "; " + VIEW_SHORT.get(r["view_geometry"], "")
        k_cls = int(r.get("num_fruit_classes") or 0)
        cls_s = f"{CLASS_SHORT[r['class_granularity']]} ({k_cls if k_cls > 0 else '--'})"
        kpi = pick_kpi(r)
        lines.append(
            f"\\citet{{{r['berkas']}}} & Counting & {can} & {sens} & {ID_SHORT[r['identity_paradigm']]} & {cls_s} & {kpi} \\\\"
        )
    lines.append(r"\midrule")
    lines.append(r"\multicolumn{7}{@{}l}{\textit{Part B: Oil Palm Non-Counting Empirical Studies Using Video, UAV, Stereo, RGB-D, or LiDAR ($n = " + str(len(op_p2_special)) + r"$)}} \\")
    for r in op_p2_special:
        can = CANOPY_HUMAN.get(r.get("canopy_geometry") or "", esc((r.get("canopy_geometry") or "").replace("_", " "), 22))
        sens = SENSOR_HUMAN.get(r.get("sensor_modality") or "", esc((r.get("sensor_modality") or "").replace("_", " "), 16)) + "; " + VIEW_SHORT.get(r["view_geometry"], "")
        k_cls = int(r.get("num_fruit_classes") or 0)
        cls_s = f"{CLASS_SHORT[r['class_granularity']]} ({k_cls if k_cls > 0 else '--'})"
        kpi = pick_kpi(r)
        lines.append(
            f"\\citet{{{r['berkas']}}} & Non-count & {can} & {sens} & {ID_SHORT[r['identity_paradigm']]} & {cls_s} & {kpi} \\\\"
        )
    lines += [
        r"\bottomrule",
        r"\end{tabular}",
        r"\begin{tablenotes}[flushleft]",
        r"\scriptsize",
        r"\item Note: Five additional public oil palm dataset descriptors (\citealp{suharjito2023annotated, omar2024outdoor, goh2025outdoor, suharjito2025oil, indriani2026sawitmvc}) are harmonised separately in Table~\ref{tab:benchmarks}. Zero evaluated algorithms perform $360^\circ$ cross-view FFB counting on standing crowns.",
        r"\end{tablenotes}",
        r"\end{table*}",
        r"",
        r"\begin{table*}[t]",
        r"\centering",
        r"\caption{Execution log of all 20 Scopus Search API queries (Q1--Q9 and MA1--MA7) executed on 28~September~2026 (UTC). Complete Boolean query strings are archived in the accompanying repository.}",
        r"\label{tab:app_queries}",
        r"\scriptsize",
        r"\setlength{\tabcolsep}{4.5pt}",
        r"\begin{tabular}{@{}L{1.1cm}L{3.2cm}R{1.6cm}R{1.4cm}L{6.9cm}@{}}",
        r"\toprule",
        r"\textbf{Query ID} & \textbf{Executed (UTC)} & \textbf{Total Hits} & \textbf{Retrieved} & \textbf{Primary Boolean Focus} \\",
        r"\midrule",
    ]
    focus_map = {
        "Q1": "Fruit/orchard/oil palm AND count/yield AND multi-view/video/track/SfM/SLAM/double-count/cross-view",
        "Q2": "TITLE(fruit/orchard/oil palm AND count/yield) AND image/vision/deep learning/detect/YOLO",
        "Q3": "Oil palm / Elaeis guineensis / FFB AND image/vision/DL/YOLO/ripeness/count",
        "Q4": "Fruit/oil palm AND ripeness/maturity/size/grade/class-wise AND count/yield AND detect/track",
        "Q5": "Fruit/orchard/oil palm AND RGB-D/depth/stereo/LiDAR/point cloud AND detect/count/localise",
        "Q6": "MOT/Re-ID/multi-camera/multi-view/counting/SfM/SLAM AND review/survey (review docs)",
        "Q7": "Fruit/oil palm AND count/yield/detect/ripeness AND image/vision/DL (review docs)",
        "Q8a": "TITLE(multi-object tracking / tracking-by-detection), top 25 cited (COMP/ENGI)",
        "Q8b": "TITLE(multi-view / multi-camera / cross-view AND detect/track/count/Re-ID), top 25 cited",
        "Q8c": "TITLE(SfM / SLAM / bundle adjustment / MVS), top 25 cited",
        "Q8d": "TITLE(object counting / crowd counting / class-agnostic counting), top 25 cited",
        "Q8e": "TITLE(re-identification AND object/vehicle/person/instance), top 25 cited",
        "Q9": "Seeded foundational CV titles (SORT/DeepSORT/BoT-SORT/StrongSORT/NeRF/3DGS/Depth Anything/SAM/DETR)",
        "MA1": "TITLE(literature review / integrative review AND methodology/guideline/framework), top 150",
        "MA2": "TITLE(SLR / systematic mapping / scoping review AND guideline/snowballing), top 100",
        "MA3": "TITLE(PRISMA / preferred reporting items), top 75",
        "MA4": "Fruit/crop AND deep learning/vision AND detect/count/yield (review docs), top 125",
        "MA5": "TITLE(RGB-D/multi-view/MOT/Re-ID/object detection/depth/SfM) (review docs), top 100",
        "MA6": "Oil palm AND image/vision/DL/ripeness/grading (review docs), all 50",
        "MA7": "Seeded review-methodology classics (Webster, Kitchenham, Wohlin, Grant, Arksey, Kraus, etc.), all 37",
    }
    for sub in ["topik", "metodologi"]:
        with (ROOT / f"scopus/{sub}/counts.csv").open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                qid = r["qid"]
                lines.append(
                    f"{qid} & {r['executed_utc']} & {int(r['total_results']):,} & {int(r['retrieved']):,} & {esc(focus_map.get(qid, ''), 125)} \\\\"
                )
    lines += [
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{table*}",
    ]

    OUT_TEX.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_TEX}: Table A.1 ({len(mvmc)} MVxMC rows), Table A.2 ({len(op_p1)} counting + {len(op_p2_special)} non-count rows), Table A.3 (20 queries).")


if __name__ == "__main__":
    main()
