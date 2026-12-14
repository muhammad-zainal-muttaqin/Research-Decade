# Analytical Memo — Shard 1 (`coder-multiview`)

**Review**: *Cross-view identity in image-based fruit counting: A systematic mapping review and a design space for class-wise inventories* (*Computers and Electronics in Agriculture*)  
**Shard**: `analysis/shards/shard1_multiview_classwise.jsonl` ($N = 329$ records; 329/329 validated via `analysis/validate_coding.py`)

---

## (a) Summary Counts from Shard 1 ($N = 329$)

### 1. Corpus Screening & Roles
| `corpus_role` | Count | % of Shard | Notes |
|---|---:|---:|---|
| `P1_COUNTING` | 258 | 78.4% | Explicit fruit counting / yield inventory |
| `P3_ORCHARD_3D_LOC_NONCOUNT` | 28 | 8.5% | Orchard/vineyard 3D reconstruction, localization, or sizing without counting eval |
| `FOUNDATIONAL_CV_TRANSFER` | 1 | 0.3% | Transferable CV tracking/3D method |
| `EXCLUDED` | 42 | 12.8% | `EC3_no_empirical_eval_or_non_english`: 27; `EC1_non_fruit_or_non_agri`: 9; `EC2_not_counting_ffb_or_3d_loc`: 6 |
| **Total Primary (`P1 + P3`)** | **286** | **86.9%** | `P2_OIL_PALM_FFB_NONCOUNT`: 0 |

### 2. Primary Studies Breakdown ($n = 286$)
- **Identity Paradigm (`identity_paradigm`)**:
  - `I0_none_single_view`: 78 (27.3%)
  - `I1_2d_motion_tracking`: 55 (19.2%)
  - `I3_3d_geometric_registration`: 54 (18.9%)
  - `I2_2d_appearance_reid_tracking`: 50 (17.5%)
  - `I4_hybrid_2d3d_or_cross_side`: 30 (10.5%)
  - `I5_density_or_regression_no_id`: 19 (6.6%)
  - **Total Multi-view / Tracking (`I1–I4`)**: **189 / 286 (66.1%)**
- **View Geometry (`view_geometry`)**:
  - `single_side_video_sequence`: 127 (44.4%)
  - `single_static_frame`: 70 (24.5%)
  - `multi_angle_encirclement`: 36 (12.6%)
  - `aerial_uav_orthomosaic_or_video`: 24 (8.4%)
  - `dual_side_row_pass`: 21 (7.3%)
  - `fixed_multi_camera_array`: 8 (2.8%)
- **Cross-Side / 360° Reconciliation (`cross_side_reconciliation`)**:
  - `yes`: **33 / 286 (11.5%)** (`no`: 253 / 286, 88.5%)
- **Class Granularity (`class_granularity`)**:
  - `C0_single_class_aggregate`: 192 (67.1%)
  - `C1_ripeness_maturity_classes`: 68 (23.8%)
  - `C4_combined_multiattr`: 15 (5.2%)
  - `C2_size_weight_grade_classes`: 6 (2.1%)
  - `C3_occlusion_defect_or_phenology_classes`: 5 (1.7%)
  - **Total Multi-class (`C1–C4`)**: **94 / 286 (32.9%)**
- **Multi-View × Multi-Class Intersection (`I1–I4` AND `C1–C4`, $n = 42$)**:
  - `unspecified_multiview_multiclass`: **28 / 42 (66.7%)**
  - `joint_multiview_3d_class_fusion`: **5 / 42 (11.9%)**
  - `identity_first_vote_or_prob_fusion`: **4 / 42 (9.5%)**
  - `best_view_or_keyframe_classification`: **3 / 42 (7.1%)**
  - `class_first_independent_tracks`: **2 / 42 (4.8%)**
  - *Crucial finding*: Among the 33 studies performing true cross-side / 360° reconciliation, only **5** (`ni2020blueberry`, `ni2021three`, `ramos2018measurement`, `timprae2025tomato`, `tsoulias2023situ`) also produce multi-class (`C1–C4`) inventories.
- **Top Crops**: `apple` (62), `tomato` (44), `grape` (30), `citrus` (29), `other_fruit` (22), `multi_crop` (21), `blueberry` (15), `strawberry` (14), `mango` (13), `sweet_pepper` (8).
- **Canopy Geometry**: `trellis_planar_wall` (138), `globular_3d_crown` (92), `low_row_bush_bed` (44), `mixed_or_unspecified` (9), `radial_360_palm_crown` (3).
- **Sensors & Detectors**: `rgb_monocular` (204), `rgbd_active_depth` (40), `rgb_stereo_multicam` (19), `lidar_plus_rgb` (14), `thermal_or_multispectral_rgb` (8), `monocular_depth_estimated` (1). Detectors are dominated by `yolo_family` (157, 54.9%).
- **Validation & Openness**: `field_single_site` (171, 59.8%) vs `field_multi_site_or_multi_season` (26, 9.1%); `image_or_video_annotation_only` (140, 49.0%) vs `both_image_and_physical_count` (69, 24.1%) and `harvest_or_physical_tree_count` (43, 15.0%); `dataset_public = yes` in only **37 / 286 (12.9%)**.

---

## (b) Top 25 Landmark Papers

### Group A: Explicit Class-Consistent Multi-View / Multi-Class Inventories (14 Studies)

1. **`kirk2021robust`** — *Crop*: `strawberry` | *Canopy*: `low_row_bush_bed` | *Paradigm*: `I2_2d_appearance_reid_tracking` (`single_side_video_sequence`) | *Classes*: `C1_ripeness_maturity_classes` (2) | *Rule*: `identity_first_vote_or_prob_fusion`
   - *Mechanism*: Two-head RNN combining Re-ID and maturity probability history across frames so ripe/unripe boundary ambiguity does not split a track into two IDs.
   - *KPIs*: `MAPE=3% (L1=7)` vs baseline `MAPE=21% (L1=41)`.
2. **`qi2024improved`** — *Crop*: `tomato` | *Canopy*: `trellis_planar_wall` | *Paradigm*: `I1_2d_motion_tracking` (`single_side_video_sequence`) | *Classes*: `C1_ripeness_maturity_classes` (5) | *Rule*: `identity_first_vote_or_prob_fusion`
   - *Mechanism*: NanoDet tracking-by-detection followed by highest-frequency ripeness selection across observations of each tracked bunch.
   - *KPIs*: `counting acc=92.79%`.
3. **`tenorio2021automatic`** — *Crop*: `tomato` | *Canopy*: `trellis_planar_wall` | *Paradigm*: `I1_2d_motion_tracking` (`single_side_video_sequence`) | *Classes*: `C1_ripeness_maturity_classes` | *Rule*: `identity_first_vote_or_prob_fusion`
   - *Mechanism*: MobileNetV1 SSD + centroid/ripeness cluster tracking with incremental average ripeness fusion per tracked tomato.
   - *KPIs*: `IoU=~89%`.
4. **`huang2019high`** — *Crop*: `tomato` | *Canopy*: `trellis_planar_wall` | *Paradigm*: `I1_2d_motion_tracking` (`single_side_video_sequence`) | *Classes*: `C4_combined_multiattr` | *Rule*: `identity_first_vote_or_prob_fusion`
   - *Mechanism*: YOLOv2 + optical flow and projective transformation tracking with offline voting across tracked frames.
   - *KPIs*: `hit rate=84.98%`.
5. **`an2024stratracker`** — *Crop*: `strawberry` | *Canopy*: `low_row_bush_bed` | *Paradigm*: `I2_2d_appearance_reid_tracking` (`single_side_video_sequence`) | *Classes*: `C1_ripeness_maturity_classes` (5) | *Rule*: `best_view_or_keyframe_classification`
   - *Mechanism*: YOLOv8n + StraTracker (FSA Re-ID + AKF) with Dual-area Counting (R1 confidence zone + R2 counting zone).
   - *KPIs*: `avg accuracy=91.93%`; `counting accuracy=90.43%, R2=0.91, GEH=2.33`; `MOTA=83.28%, HOTA=77.26%, IDs=259`.
6. **`awal2026development`** — *Crop*: `tomato` | *Canopy*: `trellis_planar_wall` | *Paradigm*: `I1_2d_motion_tracking` (`single_side_video_sequence`) | *Classes*: `C1_ripeness_maturity_classes` (3) | *Rule*: `best_view_or_keyframe_classification`
   - *Mechanism*: YOLOv11m-seg + ByteTrack + counting-region crossing with a canonical-identity layer selecting canonical class assignment.
   - *KPIs*: `90.1% GT recovery, count F1=0.898 at 0.2 m/s`.
7. **`farhoud2026instance`** — *Crop*: `citrus` | *Canopy*: `globular_3d_crown` | *Paradigm*: `I2_2d_appearance_reid_tracking` (`single_side_video_sequence`) | *Classes*: `C3_occlusion_defect_or_phenology_classes` (2) | *Rule*: `best_view_or_keyframe_classification`
   - *Mechanism*: BoT-SORT with camera-motion compensation and a virtual counting line at `0.85W` where fruit class/quality is locked.
   - *KPIs*: `mAP=0.932` (YOLOv11l static); `WMAPE=5.66%` (RT-DETR total), `WMAPE=6.97%` (YOLOv11s quality-resolved).
8. **`ogundele2025real`** — *Crop*: `strawberry` | *Canopy*: `low_row_bush_bed` | *Paradigm*: `I1_2d_motion_tracking` (`single_side_video_sequence`) | *Classes*: `C1_ripeness_maturity_classes` (3) | *Rule*: `class_first_independent_tracks`
   - *Mechanism*: YOLOv8s (C3x + small head + WIoU) paired with class-aware ByteTrack maintaining per-class Kalman state vectors.
   - *KPIs*: `mAP@0.5=92.5%`; `R2=0.914, MAPE=9.52%; R2=0.950 (ripe)`.
9. **`zhou2024advancing`** — *Crop*: `strawberry` | *Canopy*: `low_row_bush_bed` | *Paradigm*: `I2_2d_appearance_reid_tracking` (`single_side_video_sequence`) | *Classes*: `C1_ripeness_maturity_classes` (2) | *Rule*: `class_first_independent_tracks`
   - *Mechanism*: YOLOv5s + attention with MultiMap tracking-by-detection segregating and tallying ripe and unripe tracks separately (open-source).
   - *KPIs*: `6.7% overall rel error; 8.7% (ripe), 9.9% (unripe)`.
10. **`ni2021three`** (and companion **`ni2020blueberry`**) — *Crop*: `blueberry` | *Canopy*: `low_row_bush_bed` | *Paradigm*: `I3_3d_geometric_registration` (`multi_angle_encirclement`, `cross_side_reconciliation=yes`) | *Classes*: `C1_ripeness_maturity_classes` (3) | *Rule*: `joint_multiview_3d_class_fusion`
    - *Mechanism*: 3D photogrammetric reconstruction with 2D-to-3D Mask R-CNN instance mask projection fusing multi-angle maturity labels in 3D space.
    - *KPIs*: `cluster count acc=97.3%; maturity R2=0.908, RMSE=0.068; volume RMSE=2.92 cm3/cluster` (`ni2020blueberry`: `mAP@0.5=71.6%, mask acc=90.4%, 3D point cloud counting acc >97%`).
11. **`ramos2018measurement`** — *Crop*: `other_fruit` (coffee) | *Canopy*: `low_row_bush_bed` | *Paradigm*: `I3_3d_geometric_registration` (`multi_angle_encirclement`, `cross_side_reconciliation=yes`) | *Classes*: `C1_ripeness_maturity_classes` (3) | *Rule*: `joint_multiview_3d_class_fusion`
    - *Mechanism*: Monocular 3D SfM branch point cloud reconstruction with 17 geometric/color features for 3-stage maturation counting.
    - *KPIs*: `error=3.7%-8.7%, r=0.64-0.98`.
12. **`tsoulias2023situ`** — *Crop*: `apple` | *Canopy*: `trellis_planar_wall` | *Paradigm*: `I3_3d_geometric_registration` (`multi_angle_encirclement`, `cross_side_reconciliation=yes`) | *Classes*: `C4_combined_multiattr` | *Rule*: `joint_multiview_3d_class_fusion`
    - *Mechanism*: Dual-wavelength (660/905 nm) LiDAR 3D tree point cloud segmentation (4,632 fruits, 12 trees, 5 dates) jointly measuring count, size, and skin chlorophyll.
    - *KPIs*: `count R2=0.99; size R2=0.98 (RMSE=3.02%); chlorophyll R2=0.78 (RMSE=1.31%)`.
13. **`timprae2025tomato`** (`P3`) — *Crop*: `tomato` | *Canopy*: `trellis_planar_wall` | *Paradigm*: `I4_hybrid_2d3d_or_cross_side` (`multi_angle_encirclement`, `cross_side_reconciliation=yes`) | *Classes*: `C1_ripeness_maturity_classes` | *Rule*: `joint_multiview_3d_class_fusion`
    - *Mechanism*: SfM/MVS + Nerfacto 3D reconstruction + ellipsoid fitting + CIELAB ripeness tracking across daily videos.
    - *KPIs*: `size avg error=8.01%`.

### Group B: Landmark Cross-Side, 360° 3D/NeRF/Gaussian, and Multi-View Reconciliation Studies (12 Studies)

14. **`gongal2016apple`** — *Crop*: `apple` | *Canopy*: `trellis_planar_wall` | *Paradigm*: `I3_3d_geometric_registration` (`dual_side_row_pass`, `cross_side=yes`) | *Classes*: `C0`
    - *Mechanism*: Dual-side over-the-row tunnel imaging with 3D coordinate registration to remove cross-side duplicate detections.
    - *KPIs*: `identification acc=79.8%`; `dual-side acc=82% vs single-side acc=58%; duplicate error=21.1%`.
15. **`stein2016image`** — *Crop*: `mango` | *Canopy*: `globular_3d_crown` | *Paradigm*: `I4_hybrid_2d3d_or_cross_side` (`multi_angle_encirclement`, `cross_side=yes`) | *Classes*: `C0`
    - *Mechanism*: Faster R-CNN + navigation trajectory pairwise correspondences + LiDAR canopy masks + 3D triangulation.
    - *KPIs*: `individual tree error rate=1.36% (no calibration)`.
16. **`roy2019vision`** — *Crop*: `apple` | *Canopy*: `trellis_planar_wall` | *Paradigm*: `I4_hybrid_2d3d_or_cross_side` (`dual_side_row_pass`, `cross_side=yes`) | *Classes*: `C0`
    - *Mechanism*: Semi-supervised color clustering + spatial GMM + camera-motion multi-view merging + dual-side SfM tree-row reconciliation.
    - *KPIs*: `F1=0.95-0.97`; `counting acc=89%-98%; merged dual-side yield acc=91.98%-94.81%`.
17. **`dong2020semantic`** — *Crop*: `apple` | *Canopy*: `trellis_planar_wall` | *Paradigm*: `I4_hybrid_2d3d_or_cross_side` (`dual_side_row_pass`, `cross_side=yes`) | *Classes*: `C0`
    - *Mechanism*: Two-side 3D semantic merging via SfM/RGB-D + connected component intersection + inclusion-exclusion deduplication.
18. **`meyer2024fruitnerf`** — *Crop*: `multi_crop` | *Canopy*: `globular_3d_crown` | *Paradigm*: `I4_hybrid_2d3d_or_cross_side` (`multi_angle_encirclement`, `cross_side=yes`) | *Classes*: `C0`
    - *Mechanism*: Semantic Neural Radiance Field (Nerfacto + SAM/U-Net Fruit Field) + 3D cascaded point-cloud clustering.
    - *KPIs*: `avg F1=0.95 (GT masks), 0.88 (SAM masks)`.
19. **`hong2025fruitgaussian`** — *Crop*: `other_fruit` | *Canopy*: `globular_3d_crown` | *Paradigm*: `I4_hybrid_2d3d_or_cross_side` (`multi_angle_encirclement`, `cross_side=yes`) | *Classes*: `C0`
    - *Mechanism*: 3D Gaussian Splatting (3DGS) with hierarchical semantic embedding and depth regularization.
    - *KPIs*: `counting accuracy=96% (+16% over NeRF)`.
20. **`zhao2026adapting`** — *Crop*: `multi_crop` | *Canopy*: `globular_3d_crown` | *Paradigm*: `I3_3d_geometric_registration` (`multi_angle_encirclement`, `cross_side=yes`) | *Classes*: `C0`
    - *Mechanism*: LoRA-adapted SAM3 + 3D Gaussian representation + cross-view contrastive learning + 3D Hough voting and clustering.
    - *KPIs*: `F1=0.971 (plum), F1=0.977 (mango)`; `>2x 3D instance seg boost over FruitNeRF`.
21. **`wang2026semantic`** — *Crop*: `multi_crop` | *Canopy*: `globular_3d_crown` | *Paradigm*: `I4_hybrid_2d3d_or_cross_side` (`multi_angle_encirclement`, `cross_side=yes`) | *Classes*: `C0`
    - *Mechanism*: Semantic NeRF + physics-guided adaptive 3D clustering (normals + elevation + energy optimization).
    - *KPIs*: `+9.0 pp counting acc over 3D baseline (+12.9 pp on Fuji)`.
22. **`bharti2026geo`** — *Crop*: `apple` | *Canopy*: `trellis_planar_wall` | *Paradigm*: `I4_hybrid_2d3d_or_cross_side` (`dual_side_row_pass`, `cross_side=yes`) | *Classes*: `C0`
    - *Mechanism*: YOLO + CoTracker3 multi-frame tracking + 3D triangulation + iSAM2 factor-graph SLAM across dual-side passes.
    - *KPIs*: `N_pred=9739 vs N_GT=9985 (undercount=2.46%)`.
23. **`qureshi2023seeing`** — *Crop*: `apple` | *Canopy*: `trellis_planar_wall` | *Paradigm*: `I3_3d_geometric_registration` (`dual_side_row_pass`, `cross_side=yes`) | *Classes*: `C0`
    - *Mechanism*: UR5 Charuco-calibrated dual-side overarching stereo 3D fruitlet mapper.
    - *KPIs*: `two-sided count acc=81.17% vs one-sided=73.7%; size RMSE=5.9%`.
24. **`zheng2023object`** — *Crop*: `strawberry` | *Canopy*: `low_row_bush_bed` | *Paradigm*: `I4_hybrid_2d3d_or_cross_side` (`aerial_uav_orthomosaic_or_video`, `cross_side=no`) | *Classes*: `C4_combined_multiattr` (3) | *Rule*: `unspecified_multiview_multiclass`
    - *Mechanism*: Faster R-CNN on multi-view UAV raw oblique/nadir images + improved FaceNet (image + 3D position distance) clustering.
    - *KPIs*: `recognition acc=96.98% (flowers), 99.09% (unripe), 97.17% (ripe)`.
25. **`woo2026geometry`** — *Crop*: `grape` | *Canopy*: `trellis_planar_wall` | *Paradigm*: `I3_3d_geometric_registration` (`multi_angle_encirclement`, `cross_side=yes`) | *Classes*: `C0`
    - *Mechanism*: Geometry-driven triangulation + differentiable semantic 3D Gaussian ellipsoid refinement for table-grape berry counting.
    - *KPIs*: `F1=78.7-88.5% (OBB-IoU>=0.10)`; `Berry count MAE=2.5 (OPT-30) vs 3.7 (INIT) across 30 bunches`.

*(Note: Additional notable multi-view + multi-class studies include `zheng2025robust` (`MOTA=0.954`, tomato maturity with odometry), `wu2025maturity` (`mPc=72.49%`, blueberry 3-class ByteTrack), `xing2025cb` (`MOTA=82.35%`, tomato DeepSORT), and `xing2026lightweight` (`counting acc=95.2%`, cherry tomato Deep OC-SORT + MVC)).*

---

## (c) Concrete Failure Modes & Gaps Directly Observed

1. **Silent Class-Inconsistency in Multi-View Trackers (66.7% unspecified)**: Out of 42 primary studies combining multi-view/tracking (`I1–I4`) with multi-class fruit attributes (`C1–C4`), **28 (66.7%)** give no rule for resolving frame-to-frame label flips along a tracked identity. As `kirk2021robust` explicitly demonstrates, naive class-first tracking (`class_first_independent_tracks`) causes **intra-class ID splits** when a fruit sits near a ripeness boundary (e.g., turning/semi-ripe), inflating counts (`MAPE=21%` vs `3%` when maturity probability is fused along a unified Re-ID track).
2. **Cross-Side Reconciliation Remains Single-Class (`C0`)**: While 33 studies perform cross-side or 360° 3D reconciliation (reducing dual-side double counting such as the `21.1%` duplicate error in `gongal2016apple`, or achieving `<2.5%` undercount in `bharti2026geo`), **28 of 33 (84.8%)** are aggregate single-class (`C0`). Only 5 studies (`ni2020blueberry`, `ni2021three`, `ramos2018measurement`, `timprae2025tomato`, `tsoulias2023situ`) fuse multi-class attributes in 3D, and none of the recent NeRF/3DGS pipelines (`meyer2024fruitnerf`, `hong2025fruitgaussian`, `zhao2026adapting`, `wang2026semantic`) evaluate class-wise ripeness/grade inventories.
3. **2D MOT Fragility Under Field Motion, Occlusion & Neighboring Rows**: Multiple video-tracking papers report severe ID-switch inflation under camera vibration (`zhang2024stablesort` MOTA `63.4%`), low-FPS drone motion (`xieli2025pinesort`), background/distant-row fruit bleeding (`zhang2025row` showing baseline ByteTrack/DeepSORT accuracy of `40.12%`/`37.59%` jumping to `94.20%`/`96.65%` only after support-post region adaptation and TCV), and dense cluster occlusion (`xing2026lightweight`).
4. **Weak Physical Harvest Ground Truth & Single-Site Bias**: Nearly half of primary studies (`140 / 286`, 49.0%) validate only against `image_or_video_annotation_only` rather than physical harvest/tree counts, `171 / 286` (59.8%) are `field_single_site`, and only `37 / 286` (12.9%) release public datasets—hindering cross-orchard generalization and standardized benchmarking of cross-view class consistency.
