# Systematic Mapping Protocol & Coding Schema

**Manuscript Title**: *Cross-view identity in image-based fruit counting: A systematic mapping review and a design space for class-wise inventories*  
**Target Journal**: *Computers and Electronics in Agriculture* (Elsevier)  
**Guiding Methodology**: PRISMA 2020 (Page et al., 2021), PRISMA-ScR (Tricco et al., 2018), Systematic Mapping guidelines (Arksey & O'Malley, 2005; Wohlin, 2014; Sauer & Seuring, 2023; Kraus et al., 2022).

---

## 1. Corpus Roles (`corpus_role` — mutually exclusive, required for every paper)

| Code | Definition |
|---|---|
| `P1_COUNTING` | Primary empirical study performing **image-based fruit or oil-palm FFB counting / fruit-load / fruit-number yield estimation** (single-view, multi-view, video/tracking, 3D/RGB-D, density/regression). Must report an implementable method and quantitative evaluation on real or realistic fruit data. |
| `P2_OIL_PALM_FFB_NONCOUNT` | Primary empirical study on **oil palm (*Elaeis guineensis*) fresh fruit bunch (FFB)** image-based detection, segmentation, or ripeness/maturity/quality classification that does **not** perform counting/inventory estimation (retained as a distinct primary stratum to benchmark oil-palm FFB maturity/perception literature against multi-view counting for RQ4). |
| `P3_ORCHARD_3D_LOC_NONCOUNT` | Primary empirical study performing **multi-view, stereo, RGB-D, LiDAR-RGB, or 3D fruit detection/localization/mapping** in orchards, vineyards, or greenhouses (e.g., for robotic harvesting or canopy mapping) without explicit fruit counting/yield totals (retained as an auxiliary 3D geometric perception stratum). |
| `SECONDARY_REVIEW_AGRI` | Prior review, survey, systematic review, scoping review, or bibliometric study focused on agricultural fruit/crop/oil-palm detection, counting, yield estimation, ripeness grading, or agricultural vision. |
| `SECONDARY_REVIEW_CV` | General computer vision review/survey on MOT, Re-ID, multi-view/multi-camera perception, SfM/SLAM, object/crowd counting, object detection (YOLO/DETR), RGB-D, or depth estimation. |
| `FOUNDATIONAL_CV_TRANSFER` | Primary general computer vision method, architecture, tracker, 3D reconstruction/depth model, or benchmark (non-fruit domain, e.g., SORT, DeepSORT, ByteTrack, BoT-SORT, StrongSORT, MVDet, NeRF, 3DGS, Depth Anything, SAM, DETR, YOLO, ORB-SLAM, Metric3D) relevant as a cross-domain building block for the Design Space. |
| `METHODOLOGY_REVIEW` | Literature review / systematic mapping / scoping review / PRISMA / snowballing methodology paper (`MA1`–`MA3`, `MA7`). |
| `EXCLUDED` | Excluded from all synthesis roles; MUST specify `exclude_reason`. |

### Exclusion Reason Codes (`exclude_reason`, required iff `corpus_role == "EXCLUDED"`, else `""`)
- `EC0_duplicate`: Exact duplicate DOI already represented by another key in `pool/`.
- `EC1_non_fruit_or_non_agri`: Non-agricultural domain (medical, COVID, breast lesions, helmets, steel defects, generic autonomous driving/indoor scenes not part of CV transfer blocks) OR non-fruit agricultural targets (tree/palm-**tree** crown counting from aerial/satellite without fruit/FFB perception, leaf disease only, weeds, grain/wheat/rice/maize/cotton/lettuce, agricultural machinery path planning/navigation such as `autonomousnavigation`).
- `EC2_not_counting_ffb_or_3d_loc`: Image-based fruit study that performs neither counting/yield estimation, nor oil palm FFB detection/ripeness, nor multi-view/3D orchard localization (e.g., purely single-frame post-harvest tabletop/lab grading or defect inspection of non-palm fruit with no counting, purely spectral/chemical analysis, purely mechanical gripper/arm control without visual perception, or fruit 2D single-frame detection only for non-palm fruit with no counting and no 3D localization).
- `EC3_no_empirical_eval_or_non_english`: Conceptual/editorial/proposal-only paper with no quantitative evaluation, or non-English full text.

---

## 2. Structured Coding Fields for Primary Studies (`P1_COUNTING`, `P2_OIL_PALM_FFB_NONCOUNT`, `P3_ORCHARD_3D_LOC_NONCOUNT`)

All categorical fields MUST use the exact controlled vocabulary below. Never invent new enum strings; never fabricate KPI numbers (use `""` if not reported).

### A. Crop & Canopy Architecture
- `crop` (primary crop; if ≥2 distinct fruit species evaluated, use `multi_crop` and list them in `crop_detail`):
  `apple`, `oil_palm_ffb`, `citrus`, `grape`, `tomato`, `mango`, `strawberry`, `kiwifruit`, `pear`, `peach`, `cherry`, `sweet_pepper`, `blueberry`, `olive`, `banana`, `pineapple`, `litchi`, `passion_fruit`, `pomegranate`, `avocado`, `date_palm`, `coconut`, `walnut_almond`, `dragon_fruit`, `melon_cucumber`, `multi_crop`, `other_fruit`
- `crop_detail`: Free concise string (e.g., `"apple (Fuji, Gala)"`, `"oil palm FFB (Elaeis guineensis)"`, `"apple; mango; almond"`).
- `canopy_geometry`:
  - `trellis_planar_wall`: 2D vertical/V-trellis orchards, vineyards, kiwifruit pergolas/trellises, greenhouse high-wire rows
  - `globular_3d_crown`: Open 3D tree crowns (citrus, mango, avocado, olive, litchi, non-trellis apple/pear/peach/cherry/walnut)
  - `radial_360_palm_crown`: Cylindrical 360° palm crowns with layered frond axils (oil palm FFB, date palm, coconut on standing trees)
  - `low_row_bush_bed`: Low beds, bushes, or field rows (strawberry, blueberry, pineapple, watermelon, low pepper/tomato beds)
  - `postharvest_tray_conveyor_pile`: Harvested bunches/fruits in yard, ramp, conveyor, bin, grading station, or laboratory
  - `mixed_or_unspecified`

### B. Environment, Platform & Sensing Modality
- `environment`: `open_orchard_plantation`, `vineyard`, `greenhouse_protected`, `harvest_yard_conveyor_lab`, `mixed_or_synthetic`, `unspecified`
- `platform`: `handheld_smartphone_tripod`, `ground_vehicle_ugv_tractor`, `uav_drone`, `multi_camera_rig_gantry`, `robotic_manipulator_harvester`, `fixed_conveyor_station`, `benchmark_dataset_only`, `mixed`, `unspecified`
- `sensor_modality`:
  - `rgb_monocular`: Standard single RGB camera (still or video)
  - `rgb_stereo_multicam`: Calibrated stereo pair or synchronized multi-RGB camera array
  - `rgbd_active_depth`: Active RGB-D camera (RealSense, Kinect, ZED/ToF/structured light)
  - `lidar_plus_rgb`: LiDAR (3D/2D) standalone or fused with RGB/camera
  - `thermal_or_multispectral_rgb`: Thermal, NIR, hyperspectral, or multispectral (+ optional RGB)
  - `monocular_depth_estimated`: Single RGB camera paired with learned monocular depth estimation (MDE)
  - `other_or_unspecified`

### C. View Geometry & Cross-View Identity Mechanism (CORE AXIS 1 — RQ2)
- `view_geometry`:
  - `single_static_frame`: Single image per tree/cluster/unit; no overlapping multi-view association
  - `single_side_video_sequence`: Monocular/RGB-D video moving along one side of a row/plant
  - `dual_side_row_pass`: Both sides of a tree row or trellis captured (with or without explicit cross-side matching)
  - `multi_angle_encirclement`: Discrete multi-angle views or 360° orbit around individual trees/crowns
  - `fixed_multi_camera_array`: Synchronized multi-camera rig / overlapping fixed viewpoints
  - `aerial_uav_orthomosaic_or_video`: UAV nadir/oblique overlapping passes or drone video
  - `not_applicable_lab`: Conveyor/lab/stationary tabletop single shots
- `identity_paradigm`:
  - `I0_none_single_view`: Single-view detection/counting only (no cross-view identity; may use visibility ratio or none)
  - `I1_2d_motion_tracking`: 2D video tracking via motion/IoU/Kalman/optical-flow (SORT, ByteTrack, KLT, Hungarian IoU, ROI/virtual counting line)
  - `I2_2d_appearance_reid_tracking`: 2D tracking augmented with appearance embeddings / Re-ID / graph matching (DeepSORT, StrongSORT, BoT-SORT, FairMOT, custom Re-ID)
  - `I3_3d_geometric_registration`: Explicit 3D world-frame registration & deduplication via SfM, visual/LiDAR SLAM, RGB-D/stereo back-projection, 3D point-cloud/centroid clustering, or epipolar triangulation
  - `I4_hybrid_2d3d_or_cross_side`: Hybrid 2D tracking + 3D registration/SLAM/depth, explicit dual-side/360° cross-side reconciliation, or volumetric NeRF/3DGS multi-view counting
  - `I5_density_or_regression_no_id`: Density-map estimation, direct count regression, or image-level yield regression without persistent instance IDs
- `double_count_mitigation`: Concise exact mechanism (e.g., `"ByteTrack Kalman+IoU + virtual line"`, `"ORB-SLAM2 + 3D centroid clustering"`, `"dual-side trunk-anchored 3D matching"`, `"orthomosaic stitching"`, `"visibility factor regression"`, `"none"`).
- `cross_side_reconciliation`: `"yes"` (explicitly reconciles detections from opposite canopy sides or 360° encirclement to avoid cross-side double counting) or `"no"`.

### D. Class-Wise Inventory Granularity & Identity–Class Coupling (CORE AXIS 2 — RQ3)
- `class_granularity`:
  - `C0_single_class_aggregate`: Single undifferentiated fruit class (total count / fruit detection only)
  - `C1_ripeness_maturity_classes`: Multi-class by ripeness or maturity stage (e.g., unripe/under-ripe/ripe/over-ripe/empty FFB; green/turning/red)
  - `C2_size_weight_grade_classes`: Multi-class or stratified by fruit size/diameter/weight tier or commercial grade
  - `C3_occlusion_defect_or_phenology_classes`: Multi-class by occlusion state, disease/defect state, or phenology (flower/fruitlet/fruit)
  - `C4_combined_multiattr`: Combines maturity/ripeness with size, grade, defect, or occlusion attributes
- `num_fruit_classes`: Integer (e.g., `1`, `2`, `3`, `4`, `6`; `0` if unspecified).
- `class_consistency_strategy`: (How cross-view class label conflicts for the same physical fruit are resolved!)
  - `not_applicable`: Single-view (`I0`/`I5`) OR single-class (`C0`) OR non-counting single-frame study
  - `class_first_independent_tracks`: Tracks or counts separately per predicted class (susceptible to class-switching ID splits / double-counting)
  - `identity_first_vote_or_prob_fusion`: Associates instance class-agnostically first, then aggregates multi-view class predictions (majority vote, confidence-weighted sum, Bayesian fusion, track-level classifier)
  - `best_view_or_keyframe_classification`: Assigns final class from a designated keyframe / highest-confidence / least-occluded / line-crossing observation
  - `joint_multiview_3d_class_fusion`: Fuses multi-view semantic/class posteriors in 3D space (voxel/point-cloud/3D-instance fusion)
  - `unspecified_multiview_multiclass`: Study combines multi-view/tracking (`I1`–`I4`) AND multi-class (`C1`–`C4`), yet does **not** specify how conflicting cross-view class labels are reconciled!

### E. Perception Architecture, Validation & Exact Quantitative KPIs
- `detector_family`: `yolo_family`, `two_stage_rcnn_maskrcnn`, `transformer_detr_vit`, `seg_unet_deeplab_sam`, `pointcloud_3d_net`, `density_crowd_net`, `classical_color_texture_ml`, `cnn_classifier_only`, `hybrid_custom`, `unspecified`
- `specific_models`: Exact model/tracker/SLAM names from the paper (e.g., `"YOLOv8s + BoT-SORT"`, `"Mask R-CNN + SfM"`, `"ResNet-50"`).
- `validation_setting`: `field_multi_site_or_multi_season`, `field_single_site`, `greenhouse_real`, `lab_or_harvest_yard`, `public_dataset_only`, `synthetic_or_simulation`, `mixed_real_and_synthetic`, `unspecified`
- `ground_truth_type`:
  - `harvest_or_physical_tree_count`: Physical harvest count or manual on-tree ground-truth count (captures occluded fruits!)
  - `image_or_video_annotation_only`: Ground truth derived solely from manual image/video bounding-box or frame annotations (misses fully hidden fruits)
  - `both_image_and_physical_count`: Evaluates detection/tracking on annotated frames AND total/class counts against physical tree/harvest counts
  - `3d_position_or_lab_gt`: 3D coordinate/laser/ruler measurement or labeled grading/ripeness ground truth (typical for `P2`/`P3`)
  - `not_reported`
- `dataset_public`: `"yes"` or `"no"` (plus `dataset_name` string if named/public).
- **Exact Quantitative KPIs** (verbatim numbers from text; leave `""` if not reported — NEVER fabricate!):
  - `kpi_detection` (e.g., `"mAP@0.5=91.4%, F1=0.89"`)
  - `kpi_counting` (e.g., `"R2=0.94, MAE=2.3 fruits/tree, MAPE=6.8%"`)
  - `kpi_tracking` (e.g., `"MOTA=82.1%, IDF1=85.4%, IDSW=14"`)
  - `kpi_classification` (e.g., `"ripeness acc=93.2% (4 classes)"`)
  - `kpi_speed_fps` (e.g., `"34.5 FPS on Jetson Orin NX"`)
  - `evidence_quote`: 1 concise sentence anchoring key coded decisions directly to text facts.

---

## 3. Extra Fields for Non-Primary Roles (Shard 4)
- For `SECONDARY_REVIEW_AGRI`: populate `review_type` (`systematic_review`, `systematic_mapping`, `scoping_review`, `narrative_review`, `bibliometric_review`), `review_year_span`, `review_num_studies`, `covers_cross_view_identity` (`none`, `brief_mention`, `partial_subsection`, `central_focus`), `covers_class_wise_inventory` (`none`, `brief_mention`, `partial_subsection`, `central_focus`), `covers_oil_palm_ffb` (`none`, `mention`, `dedicated`), and `evidence_quote`.
- For `FOUNDATIONAL_CV_TRANSFER` and `SECONDARY_REVIEW_CV`: populate `cv_transfer_layer` (`detector_segmenter`, `tracking_reid`, `multiview_multicam`, `depth_rgbd_fusion`, `3d_recon_slam_nerf_3dgs`, `object_crowd_counting`, `cv_survey`) and `evidence_quote`.
- For `METHODOLOGY_REVIEW`: populate `evidence_quote` summarizing its methodological role in Section 2.
