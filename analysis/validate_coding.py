#!/usr/bin/env python3
"""Validator ketat untuk file hasil coding JSONL pekerja swarm."""
import argparse
import json
import sys
from pathlib import Path

VALID_ROLES = {
    "P1_COUNTING",
    "P2_OIL_PALM_FFB_NONCOUNT",
    "P3_ORCHARD_3D_LOC_NONCOUNT",
    "SECONDARY_REVIEW_AGRI",
    "SECONDARY_REVIEW_CV",
    "FOUNDATIONAL_CV_TRANSFER",
    "METHODOLOGY_REVIEW",
    "EXCLUDED",
}
PRIMARY_ROLES = {"P1_COUNTING", "P2_OIL_PALM_FFB_NONCOUNT", "P3_ORCHARD_3D_LOC_NONCOUNT"}

VALID_EXCL = {
    "EC0_duplicate",
    "EC1_non_fruit_or_non_agri",
    "EC2_not_counting_ffb_or_3d_loc",
    "EC3_no_empirical_eval_or_non_english",
}
VALID_CROPS = {
    "apple", "oil_palm_ffb", "citrus", "grape", "tomato", "mango", "strawberry",
    "kiwifruit", "pear", "peach", "cherry", "sweet_pepper", "blueberry", "olive",
    "banana", "pineapple", "litchi", "passion_fruit", "pomegranate", "avocado",
    "date_palm", "coconut", "walnut_almond", "dragon_fruit", "melon_cucumber",
    "multi_crop", "other_fruit",
}
VALID_CANOPY = {
    "trellis_planar_wall", "globular_3d_crown", "radial_360_palm_crown",
    "low_row_bush_bed", "postharvest_tray_conveyor_pile", "mixed_or_unspecified",
}
VALID_ENV = {
    "open_orchard_plantation", "vineyard", "greenhouse_protected",
    "harvest_yard_conveyor_lab", "mixed_or_synthetic", "unspecified",
}
VALID_PLAT = {
    "handheld_smartphone_tripod", "ground_vehicle_ugv_tractor", "uav_drone",
    "multi_camera_rig_gantry", "robotic_manipulator_harvester",
    "fixed_conveyor_station", "benchmark_dataset_only", "mixed", "unspecified",
}
VALID_SENSOR = {
    "rgb_monocular", "rgb_stereo_multicam", "rgbd_active_depth", "lidar_plus_rgb",
    "thermal_or_multispectral_rgb", "monocular_depth_estimated", "other_or_unspecified",
}
VALID_VIEW = {
    "single_static_frame", "single_side_video_sequence", "dual_side_row_pass",
    "multi_angle_encirclement", "fixed_multi_camera_array",
    "aerial_uav_orthomosaic_or_video", "not_applicable_lab",
}
VALID_ID = {
    "I0_none_single_view", "I1_2d_motion_tracking", "I2_2d_appearance_reid_tracking",
    "I3_3d_geometric_registration", "I4_hybrid_2d3d_or_cross_side",
    "I5_density_or_regression_no_id",
}
VALID_CLASS = {
    "C0_single_class_aggregate", "C1_ripeness_maturity_classes",
    "C2_size_weight_grade_classes", "C3_occlusion_defect_or_phenology_classes",
    "C4_combined_multiattr",
}
VALID_CONSIST = {
    "not_applicable", "class_first_independent_tracks",
    "identity_first_vote_or_prob_fusion", "best_view_or_keyframe_classification",
    "joint_multiview_3d_class_fusion", "unspecified_multiview_multiclass",
}
VALID_DET = {
    "yolo_family", "two_stage_rcnn_maskrcnn", "transformer_detr_vit",
    "seg_unet_deeplab_sam", "pointcloud_3d_net", "density_crowd_net",
    "classical_color_texture_ml", "cnn_classifier_only", "hybrid_custom", "unspecified",
}
VALID_VAL = {
    "field_multi_site_or_multi_season", "field_single_site", "greenhouse_real",
    "lab_or_harvest_yard", "public_dataset_only", "synthetic_or_simulation",
    "mixed_real_and_synthetic", "unspecified",
}
VALID_GT = {
    "harvest_or_physical_tree_count", "image_or_video_annotation_only",
    "both_image_and_physical_count", "3d_position_or_lab_gt", "not_reported",
}
VALID_REV_TYPE = {
    "systematic_review", "systematic_mapping", "scoping_review",
    "narrative_review", "bibliometric_review",
}
VALID_COV = {"none", "brief_mention", "partial_subsection", "central_focus"}
VALID_PALM_COV = {"none", "mention", "dedicated"}
VALID_CV_LAYER = {
    "detector_segmenter", "tracking_reid", "multiview_multicam",
    "depth_rgbd_fusion", "3d_recon_slam_nerf_3dgs", "object_crowd_counting", "cv_survey",
}


def validate(shard_path: Path, coded_path: Path):
    expected = {}
    for line in shard_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            obj = json.loads(line)
            expected[obj["berkas"]] = obj

    seen = {}
    errors = []
    for ln, line in enumerate(coded_path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError as e:
            errors.append(f"L{ln}: invalid JSON ({e})")
            continue
        k = r.get("berkas")
        if not k or k not in expected:
            errors.append(f"L{ln}: unknown berkas={k!r}")
            continue
        if k in seen:
            errors.append(f"L{ln}: duplicate berkas={k}")
            continue
        seen[k] = r

        role = r.get("corpus_role")
        if role not in VALID_ROLES:
            errors.append(f"{k}: invalid corpus_role={role!r}")
            continue
        if not (r.get("evidence_quote") or "").strip():
            errors.append(f"{k}: missing evidence_quote")

        if role == "EXCLUDED":
            if r.get("exclude_reason") not in VALID_EXCL:
                errors.append(f"{k}: invalid exclude_reason={r.get('exclude_reason')!r}")
        elif role in PRIMARY_ROLES:
            checks = [
                ("crop", VALID_CROPS),
                ("canopy_geometry", VALID_CANOPY),
                ("environment", VALID_ENV),
                ("platform", VALID_PLAT),
                ("sensor_modality", VALID_SENSOR),
                ("view_geometry", VALID_VIEW),
                ("identity_paradigm", VALID_ID),
                ("class_granularity", VALID_CLASS),
                ("class_consistency_strategy", VALID_CONSIST),
                ("detector_family", VALID_DET),
                ("validation_setting", VALID_VAL),
                ("ground_truth_type", VALID_GT),
            ]
            for field, allowed in checks:
                if r.get(field) not in allowed:
                    errors.append(f"{k}: invalid {field}={r.get(field)!r}")
            if r.get("cross_side_reconciliation") not in {"yes", "no"}:
                errors.append(f"{k}: cross_side_reconciliation must be yes/no")
            if r.get("dataset_public") not in {"yes", "no"}:
                errors.append(f"{k}: dataset_public must be yes/no")
            if not isinstance(r.get("num_fruit_classes"), int):
                errors.append(f"{k}: num_fruit_classes must be int")
            # Logical consistency check: multi-view + multi-class must NOT be "not_applicable"
            if (
                r.get("identity_paradigm") in {"I1_2d_motion_tracking", "I2_2d_appearance_reid_tracking", "I3_3d_geometric_registration", "I4_hybrid_2d3d_or_cross_side"}
                and r.get("class_granularity") != "C0_single_class_aggregate"
                and r.get("class_consistency_strategy") == "not_applicable"
            ):
                errors.append(f"{k}: multi-view + multi-class study cannot have class_consistency_strategy='not_applicable' (use specific strategy or 'unspecified_multiview_multiclass')")
        elif role == "SECONDARY_REVIEW_AGRI":
            if r.get("review_type") not in VALID_REV_TYPE:
                errors.append(f"{k}: invalid review_type={r.get('review_type')!r}")
            if r.get("covers_cross_view_identity") not in VALID_COV:
                errors.append(f"{k}: invalid covers_cross_view_identity")
            if r.get("covers_class_wise_inventory") not in VALID_COV:
                errors.append(f"{k}: invalid covers_class_wise_inventory")
            if r.get("covers_oil_palm_ffb") not in VALID_PALM_COV:
                errors.append(f"{k}: invalid covers_oil_palm_ffb")
        elif role in {"FOUNDATIONAL_CV_TRANSFER", "SECONDARY_REVIEW_CV"}:
            if r.get("cv_transfer_layer") not in VALID_CV_LAYER:
                errors.append(f"{k}: invalid cv_transfer_layer={r.get('cv_transfer_layer')!r}")

    missing = sorted(set(expected) - set(seen))
    if missing:
        errors.append(f"MISSING {len(missing)} keys from shard: {missing[:15]}")

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):")
        for e in errors[:50]:
            print("  -", e)
        sys.exit(1)
    print(f"VALIDATION PASSED: {len(seen)}/{len(expected)} records valid in {coded_path.name}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", required=True)
    ap.add_argument("--coded", required=True)
    args = ap.parse_args()
    validate(Path(args.shard), Path(args.coded))
