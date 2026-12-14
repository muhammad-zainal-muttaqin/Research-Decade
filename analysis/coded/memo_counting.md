# Memo Analitis Shard 2 (`coder-counting`): Pencacahan Buah dan Persepsi 3D/RGB-D/LiDAR di Kebun Buah

**Cakupan**: 297 kandidat studi pada `analysis/shards/shard2_counting_3d.jsonl`, seluruhnya telah dibaca secara semantik dan tervalidasi (`VALIDATION PASSED: 297/297 records valid in worker_counting.jsonl`).

---

## (a) Ringkasan Statistik Shard 2 (N = 297)

### Distribusi Peran Korpus (`corpus_role`)
| Peran Korpus | Jumlah | Persentase |
|---|---:|---:|
| `P1_COUNTING` | 191 | 64,3% |
| `P3_ORCHARD_3D_LOC_NONCOUNT` | 80 | 26,9% |
| `EXCLUDED` | 25 | 8,4% |
| `SECONDARY_REVIEW_AGRI` | 1 | 0,3% |
| **Total** | **297** | **100,0%** |

- **Rincian `EXCLUDED` (n = 25)**:
  - `EC3_no_empirical_eval_or_non_english`: 18 (14 naskah berbahasa Mandarin lengkap + 4 artikel data *Data in Brief* tanpa evaluasi empiris model, yakni `barbole2023grapesnet`, `genemola2019kfuji`, `genemola2021pfuji`, `genemola2024amodalapplesize`)
  - `EC2_not_counting_ffb_or_3d_loc`: 4 (`achraf2024segmentation`, `ahmed2025estimating`, `cheng2016detection`, `yolov5s-bc-an-improved-yolov5s-based-method-for-real-time-apple-detection`)
  - `EC1_non_fruit_or_non_agri`: 3 (`bakas2025uav` pencacahan pohon/baris jeruk; `ballenaruiz2025automated` buah kapas *Gossypium barbadense*; `ye2012fruit` regresi kanopi multispektral tanpa deteksi buah)
- **`SECONDARY_REVIEW_AGRI` (n = 1)**: `anand2024fruit` (bab buku tinjauan naratif).

### Profil Studi `P1_COUNTING` (n = 191)
- **Paradigma Identitas (`identity_paradigm`)**:
  - `I0_none_single_view`: 126 (66,0%)
  - `I5_density_or_regression_no_id`: 41 (21,5%)
  - `I3_3d_geometric_registration`: 11 (5,8%)
  - `I1_2d_motion_tracking`: 10 (5,2%)
  - `I4_hybrid_2d3d_or_cross_side`: 3 (1,6% — `bellocchio2022novel`, `hani2020comparative`, `wang2012design`)
- **Geometri Pandang (`view_geometry`)**: `single_static_frame` (133), `aerial_uav_orthomosaic_or_video` (22), `single_side_video_sequence` (13), `dual_side_row_pass` (12), `multi_angle_encirclement` (6), `not_applicable_lab` (3), `fixed_multi_camera_array` (2).
- **Rekonsiliasi Lintas-Sisi (`cross_side_reconciliation`)**: Hanya **7 dari 191 (3,7%)** studi `P1_COUNTING` yang melakukan rekonsiliasi eksplisit lintas sisi/360° (`bellocchio2022novel`, `hani2020comparative`, `herrerohuerta2015vineyard`, `rist2018high`, `wang2012design`, `zhang2022complete`, plus 1 studi 3D `genemola2020fruitb` / `genemola2021field` pada `P3`).
- **Modalitas Sensor (`sensor_modality`)**: `rgb_monocular` (165; 86,4%), `rgbd_active_depth` (12), `lidar_plus_rgb` (7), `monocular_depth_estimated` (3), `thermal_or_multispectral_rgb` (2), `rgb_stereo_multicam` (2).
- **Granularitas Kelas (`class_granularity`)**: `C0_single_class_aggregate` (169; 88,5%), `C1_ripeness_maturity_classes` (13), `C3_occlusion_defect_or_phenology_classes` (9). Tidak ada studi `P1` di Shard 2 yang menggabungkan pelacakan multi-pandang dengan klasifikasi kematangan/ukuran multi-kelas secara eksplisit (kecuali `shao2024feasibility` di lab HSL dan `kutyrev2025uav` untuk buah di pohon vs jatuh).
- **Protokol Ground Truth (`ground_truth_type`)**: `image_or_video_annotation_only` (116; 60,7%), `both_image_and_physical_count` (47; 24,6%), `harvest_or_physical_tree_count` (25; 13,1%), `3d_position_or_lab_gt` (3; 1,6%).
- **Komoditas Teratas**: `grape` (45), `apple` (33), `multi_crop` (25), `citrus` (22), `mango` (18), `other_fruit` (10), `tomato` (8).

### Profil Studi `P3_ORCHARD_3D_LOC_NONCOUNT` (n = 80)
- **Modalitas Sensor**: `rgbd_active_depth` (60; 75,0%), `rgb_stereo_multicam` (8), `lidar_plus_rgb` (6), `rgb_monocular` (4), `monocular_depth_estimated` (2).
- **Paradigma Identitas**: `I0_none_single_view` (70; 87,5%), `I3_3d_geometric_registration` (10; 12,5%).
- **Ground Truth**: `3d_position_or_lab_gt` (54; 67,5%), `image_or_video_annotation_only` (26; 32,5%).
- **Komoditas Teratas**: `apple` (34), `tomato` (11), `citrus` (8), `multi_crop` (5).

---

## (b) Studi Landmark

### Top 20 Landmark Studi Pencacahan Pandang-Tunggal & Penskalaan Oklusi (`P1_COUNTING`)
| No | `berkas` | Komoditas | Sensor | Geometri Pandang | Protokol GT | KPI Verbatim |
|---:|---|---|---|---|---|---|
| 1 | `chen2017counting` | orange; apple | `rgb_monocular` | `single_static_frame` | `image_or_video_annotation_only` | `L2 error=13.8 (oranges), 10.5 (apples)` |
| 2 | `koirala2021attempting` | mango | `rgb_monocular` | `dual_side_row_pass` | `harvest_or_physical_tree_count` | `R2=0.98 (n=98 trees, RF); 1.6% error (880 trees, MLP) vs 13.6% reference` |
| 3 | `sarron2023fruit` | mango | `rgb_monocular` | `dual_side_row_pass` | `both_image_and_physical_count` | `F1=0.89 (YOLOv5); R2=0.66, NRMSE=11% (LM4_sqrt) vs R2=0.34, NRMSE=20% (LM1)` |
| 4 | `victorino2022overcoming` | grape | `rgb_monocular` | `single_static_frame` | `harvest_or_physical_tree_count` | `bunch exposure R2=0.80; pooled yield error=0.2%` |
| 5 | `victorino2022comparing` | grape | `rgb_monocular` | `single_static_frame` | `both_image_and_physical_count` | `R2=0.86 (validation); absolute error <10% in most cultivars` |
| 6 | `palacios2023early` | grape | `rgb_monocular` | `single_static_frame` | `both_image_and_physical_count` | `F1=0.72; actual berries RMSE=195, NRMSE=23.83%, R2=0.79; yield R2=0.83` |
| 7 | `aquino2023olive` | olive | `rgb_monocular` | `dual_side_row_pass` | `both_image_and_physical_count` | `RMSE=0.9914 kg/sample point, overestimation=2.64%, avg error=0.457 kg/tree` |
| 8 | `moreira2026yolo` | grape | `rgb_monocular` | `single_static_frame` | `both_image_and_physical_count` | `F1=0.954 (YOLOv11n); visible R2 >0.97, MAPE=4.764%; visible-to-total R2=0.860` |
| 9 | `buayai2021end` | grape | `rgb_monocular` | `single_static_frame` | `harvest_or_physical_tree_count` | `MAE=2.70 (42-51 berry range) to 6.17 (82-91 berry range)` |
| 10 | `quinones2025gcnet` | grape | `rgb_monocular` | `not_applicable_lab` | `harvest_or_physical_tree_count` | `R2=0.96, MAE -10% vs baselines` |
| 11 | `bhattarai2024agregnet` | apple | `rgb_monocular` | `single_static_frame` | `image_or_video_annotation_only` | `mAP=0.93 (fruit), 0.81 (flower); SSIM=0.910, pMAE=5.6% (fruit)` |
| 12 | `bhattarai2022weakly` | apple | `rgb_monocular` | `single_static_frame` | `image_or_video_annotation_only` | `MAE=2.9, RMSE=4.3 (apple fruit); MAE=12.0, RMSE=18.4 (apple flower)` |
| 13 | `bellocchio2019weakly` | olive; almond; apple | `rgb_monocular` | `single_static_frame` | `image_or_video_annotation_only` | WS-COUNT dengan label biner *presence-absence* dan konsistensi spasial |
| 14 | `coviello2020gbcnet` | grape | `rgb_monocular` | `single_static_frame` | `image_or_video_annotation_only` | `MAE=0.85%-11.73% (CR1), 7.24% (CR2)` (35.668 beri beranotasi) |
| 15 | `akai2020distortion` | grape | `rgb_monocular` | `single_static_frame` | `image_or_video_annotation_only` | `MAE=5.18, MSE=6.24 bunches/image` (kamera omnidireksional) |
| 16 | `cheng2017early` | apple | `rgb_monocular` | `single_static_frame` | `harvest_or_physical_tree_count` | `R2=0.81, MAPE=10.7%, RMSE=2.34 kg/tree (early); R2=0.83, MAPE=8.9% (ripening)` |
| 17 | `sapkota2026comprehensive` | apple | `rgbd_active_depth` | `single_static_frame` | `image_or_video_annotation_only` | `mAP@50=0.935 (YOLOv9 GELAN); RMSE=4.51-4.96, MAE=3.85-7.73 (YOLO11n)` |
| 18 | `mengsuwan2024chatgpt` | coffee cherry | `rgb_monocular` | `single_static_frame` | `image_or_video_annotation_only` | `R2=0.92 (T-Rex), 0.90 (YOLOv8), 0.36/0.46 (GPT-4V)` |
| 19 | `palacio2024geographic` | coffee cherry | `rgb_monocular` | `single_static_frame` | `both_image_and_physical_count` | `R2=0.59 (Peru), 0.71 (Colombia), 0.72 (combined)` (2.968 pohon) |
| 20 | `devanna2023automated` | grape | `rgbd_active_depth` | `single_static_frame` | `both_image_and_physical_count` | `R2=0.671, mean error=1.87 vs visual GT; R2=0.157, mean error=5.93 vs harvest GT` |

### Top 15 Landmark Studi Lokalisasi, Pemetaan & Pencacahan 3D/RGB-D/LiDAR (`P1` & `P3`)
| No | `berkas` | Peran | Komoditas | Sensor | Geometri Pandang | Protokol GT | KPI Verbatim |
|---:|---|---|---|---|---|---|---|
| 1 | `hani2020comparative` | `P1` | apple | `rgb_monocular` (SfM) | `dual_side_row_pass` | `both_image_and_physical_count` | `yield estimation accuracy=95.56%-97.83%` |
| 2 | `bellocchio2022novel` | `P1` | mango; apple; olive; almond | `monocular_depth_estimated` | `dual_side_row_pass` | `both_image_and_physical_count` | `MAE=27.66, RMSE=35.16, MAEP=15.52% (ACFR-Mangoes); RMSE=97.79 (dual-side)` |
| 3 | `wang2012design` | `P1` | apple | `rgb_stereo_multicam` | `dual_side_row_pass` | `harvest_or_physical_tree_count` | `-3.2% error (~480 trees); -41.3% uncalibrated / 0.4% calibrated (~240 unthinned trees)` |
| 4 | `apoloapolo2020cloud` | `P1` | apple | `rgb_monocular` (SfM) | `aerial_uav_orthomosaic_or_video` | `both_image_and_physical_count` | `R2=0.86, MAE=10.35 vs in-situ; R2=0.80, MAE=128.56 vs total harvested/tree` |
| 5 | `scalisi2021reliability` | `P1` | apple | `lidar_plus_rgb` | `dual_side_row_pass` | `harvest_or_physical_tree_count` | `fruit RMSE=5 fruit/tree, yield RMSE=1 kg/tree; orchard error <5%` |
| 6 | `scalisi2024detecting` | `P1` | pear | `lidar_plus_rgb` | `dual_side_row_pass` | `both_image_and_physical_count` | `fruit count error <6.5% (2.2% SE in 2D); blush R2=0.67, RMSE=3.70%` |
| 7 | `tsoulias2020apple` | `P1` | apple | `lidar_plus_rgb` | `single_side_video_sequence` | `both_image_and_physical_count` | `F1=89.5; 85.4%-94.8% of GT fruit count; diameter R2adj=0.95, RMSE=9.5%` |
| 8 | `mendez2019field` | `P1` | citrus | `lidar_plus_rgb` | `multi_angle_encirclement` | `harvest_or_physical_tree_count` | `R2=0.63 (p=0.01, pruned); non-significant unpruned (p=0.18)` |
| 9 | `zhang2022complete` | `P1` | holly | `rgb_monocular` | `multi_angle_encirclement` | `both_image_and_physical_count` | `Statistical Rate >96% (R<=1.2m), >95% (R<=1.6m)` |
| 10 | `genemola2020fruitb` | `P3` | apple | `rgb_monocular` (SfM) | `multi_angle_encirclement` | `3d_position_or_lab_gt` | `F1=0.816 (2D) -> 0.881 (3D SfM)` (11 pohon, 1.455 apel) |
| 11 | `genemola2019fruit` | `P3` | apple | `lidar_plus_rgb` | `single_side_video_sequence` | `3d_position_or_lab_gt` | `localization=87.5%, identification=82.4%, F1=0.858` |
| 12 | `kang2022accurate` | `P3` | apple | `lidar_plus_rgb` | `single_static_frame` | `3d_position_or_lab_gt` | `3D loc SD=0.245 cm (0.5m), 0.227 cm (1.2m), 0.275 cm (1.8m)` (5x lebih akurat dr D455) |
| 13 | `neupane2021evaluation` | `P3` | mango | `rgbd_active_depth` | `single_static_frame` | `3d_position_or_lab_gt` | `Azure Kinect @1.5m sunlight: RMSE=6 mm, bias=17 mm, SD=2 mm, fill=100%` |
| 14 | `fu2026mt` | `P3` | apple | `lidar_plus_rgb` | `single_static_frame` | `3d_position_or_lab_gt` | `mAP50=93.1%; centroid error <20 mm, radius error <2.5 mm; 27.01 FPS` |
| 15 | `liu2024ff3d` | `P3` | apple | `rgbd_active_depth` | `single_static_frame` | `3d_position_or_lab_gt` | `AP=76.3%, AR=92.3%; 3D Euclidean error <6.2 mm` |

---

## (c) Bottleneck Metodologis Utama dari Shard 2

1. **Ketimpangan Ground Truth (Anotasi Citra vs Panen Fisik)**: Sebanyak **60,7% (116/191)** studi `P1_COUNTING` hanya memvalidasi terhadap anotasi kotak/titik pada citra (`image_or_video_annotation_only`), yang secara sistematis mengabaikan buah tersembunyi di dalam tajuk. Studi yang membandingkan kedua protokol menunjukkan jurang akurasi yang tajam: misalnya `devanna2023automated` mencatat `R2=0.671` terhadap anotasi visual citra namun jatuh ke `R2=0.157` terhadap hasil panen fisik anggur; `apoloapolo2020cloud` mencatat `MAE=10.35` terhadap penghitungan visual *in-situ* namun `MAE=128.56` buah/pohon terhadap panen total.
2. **Bias Buah Tersembunyi & Kerapuhan Kalibrasi Oklusi Lintas-Musim/Kultivar**: Faktor penskalaan atau regresi oklusi berbasis citra 2D sangat rapuh terhadap perubahan musim, kultivar, dan kepadatan kanopi. `koirala2021attempting` membuktikan bahwa model RF/MLP dengan `R2=0.98` pada musim yang sama gagal menggeneralisasi ke musim berikutnya; `sarron2023fruit` pada 325 pohon mangga di 27 kebun menunjukkan model linier sederhana hanya mencapai `R2=0.34` (`NRMSE=20%`) sebelum memasukkan kovariat wilayah dan sistem tanam (`R2=0.66, NRMSE=11%`); `mendez2019field` mendapati LiDAR 3D signifikan pada jeruk terpangkas (`R2=0.63`) tetapi gagal total pada pohon tak terpangkas (`p=0.18`).
3. **Kegagalan Sensor RGB-D Aktif di Bawah Sinar Matahari & Keterbatasan Jarak**: Sebagian besar studi `P3` (75,0%) bergantung pada sensor RGB-D aktif (`RealSense`, `Kinect`), namun di lapangan terbuka mengalami lubang kedalaman (*depth holes*) dan degradasi di bawah sinar matahari langsung (`wang2017tree`, `nguyen2016detection` harus memakai perisai cahaya, `kaukab2024improving`, `sun2022noise`). Benchmark `neupane2021evaluation` terhadap 8 kamera menunjukkan hanya kamera Time-of-Flight (`Azure Kinect`, `Blaze 101`) yang memenuhi spesifikasi `<20 mm` RMSE pada jarak 1,5–2 m di bawah matahari, sedangkan LiDAR solid-state (`kang2022accurate`) mencapai presisi 5 kali lebih baik daripada `RealSense D455` (`0.23 cm` vs `~1.1 cm`).
4. **Ketiadaan Identitas Lintas-Pandang dan Konsistensi Kelas**: Hanya **12,6% (24/191)** studi `P1_COUNTING` di Shard 2 yang menerapkan pelacakan atau registrasi multi-pandang (`I1`/`I3`/`I4`), dan hanya **3,7% (7/191)** yang merekonsiliasi sisi tajuk berlawanan. Lebih jauh, hampir tidak ada studi yang menggabungkan identitas lintas-pandang dengan klasifikasi kematangan/ukuran multi-kelas (`class_granularity` didominasi `C0_single_class_aggregate` sebesar 88,5%), mengonfirmasi kesenjangan utama yang menjadi fokus kerangka *Design Space* tinjauan ini.
