# Memo Analitis RQ4 — The Oil Palm FFB Stress Test (Shard 3, n = 179)

Dokumen ini menyajikan sintesis penuh atas 179 kandidat studi kelapa sawit (*Elaeis guineensis*) / tandan buah segar (*fresh fruit bunch*, FFB) dalam `analysis/shards/shard3_oilpalm.jsonl` berdasarkan pengkodean teks penuh pada `analysis/coded/worker_oilpalm.jsonl` (tervalidasi `179/179 records valid`).

---

## (a) Distribusi Lengkap 179 Studi pada Shard 3

### 1. Distribusi Peran Korpus (`corpus_role`)

| `corpus_role` | Jumlah | Persentase | Keterangan Utama |
|---|---:|---:|---|
| `P2_OIL_PALM_FFB_NONCOUNT` | 162 | 90,5% | Deteksi, segmentasi, estimasi massa/volume/minyak, atau klasifikasi kematangan FFB/brondolan (*loose fruitlets*) **tanpa pencacahan** (termasuk 4 artikel dataset publik). |
| `P1_COUNTING` | 9 | 5,0% | Studi empiris pencacahan FFB, *unstripped bunch* (USB), atau brondolan (*loose fruitlets*). |
| `EXCLUDED` | 5 | 2,8% | `EC1_non_fruit_or_non_agri`: 2 (penghitungan tajuk pohon sawit dari UAV, bukan FFB: `jupriyanto2018uav`, `pragatheesh2025deep`); `EC2_not_counting_ffb_or_3d_loc`: 2 (`fadillah2025enhanced` *super-resolution* ESRGAN tanpa deteksi/klasifikasi/hitung; `narendran2024palm` konsep sensor PIR/tekanan non-citra); `EC3_no_empirical_eval_or_non_english`: 1 (`saechen2023oil` teks penuh berbahasa Thailand). |
| `SECONDARY_REVIEW_AGRI` | 3 | 1,7% | Tinjauan naratif khusus inspeksi mutu/kematangan FFB sawit (`hidayat2024oil`, `makky2016trend`, `patkar2018challenging`); ketiganya `covers_cross_view_identity = "none"` dan `covers_class_wise_inventory = "none"`. |
| **Total** | **179** | **100,0%** | |

### 2. Konteks Pengambilan Citra pada 171 Studi Primer (`P1_COUNTING` + `P2_OIL_PALM_FFB_NONCOUNT`)

| Dimensi | Kategori | Jumlah | Persentase (dari 171) |
|---|---|---:|---:|
| **Lingkungan (`environment`)** | `harvest_yard_conveyor_lab` (pabrik, *loading ramp*, konveyor, TPH, lab) | 99 | 57,9% |
| | `open_orchard_plantation` (kebun/pohon berdiri atau lantai kebun) | 70 | 40,9% |
| | `mixed_or_synthetic` | 2 | 1,2% |
| **Geometri Kanopi (`canopy_geometry`)** | `postharvest_tray_conveyor_pile` | 99 | 57,9% |
| | `radial_360_palm_crown` (tandan pada tajuk pohon berdiri) | 40 | 23,4% |
| | `mixed_or_unspecified` | 21 | 12,3% |
| | `low_row_bush_bed` (brondolan/tandan di lantai tanah kebun) | 11 | 6,4% |
| **Modalitas Sensor (`sensor_modality`)** | `rgb_monocular` | 137 | 80,1% |
| | `thermal_or_multispectral_rgb` | 24 | 14,0% |
| | `rgbd_active_depth` | 5 | 2,9% |
| | `lidar_plus_rgb` | 2 | 1,2% |
| | `other_or_unspecified` (radar 2,4 GHz + timbangan / laser garis) | 2 | 1,2% |
| | `rgb_stereo_multicam` | 1 | 0,6% |
| **Geometri Pandang (`view_geometry`)** | `not_applicable_lab` | 94 | 55,0% |
| | `single_static_frame` | 61 | 35,7% |
| | `single_side_video_sequence` | 10 | 5,8% |
| | `aerial_uav_orthomosaic_or_video` | 3 | 1,8% |
| | `multi_angle_encirclement` | 2 | 1,2% |
| | `fixed_multi_camera_array` | 1 | 0,6% |
| **Paradigma Identitas (`identity_paradigm`)** | `I0_none_single_view` | 164 | 95,9% |
| | `I1_2d_motion_tracking` | 4 | 2,3% |
| | `I3_3d_geometric_registration` | 2 | 1,2% |
| | `I4_hybrid_2d3d_or_cross_side` | 1 | 0,6% |
| **Ketersediaan Dataset Publik (`dataset_public`)** | `no` / `yes` | 151 / 20 | 88,3% / 11,7% |

**Temuan Kunci (a):** Mayoritas mutlak riset visi komputer sawit (90,5% dari korpus; 95,9% studi primer memakai `I0_none_single_view`) berfokus pada deteksi atau klasifikasi kematangan *single-frame*, dan lebih dari separuhnya (57,9%) dilakukan pada tandan pascapanen (*ramp*/konveyor/lab), bukan pada tajuk pohon berdiri (`radial_360_palm_crown`, 23,4%).

---

## (b) Inventaris Lengkap Studi Pencacahan (`P1_COUNTING`) & Persepsi Multi-View/Video/3D/UAV/RGB-D/LiDAR

### 1. Seluruh Studi Pencacahan FFB / Brondolan (`P1_COUNTING`, n = 9)

**Tidak ada satu pun studi dalam korpus yang mengimplementasikan dan mengevaluasi algoritma pencacahan FFB multi-sudut berbasis identitas lintas-pandang pada tajuk pohon sawit berdiri 360°.** Kesembilan studi `P1_COUNTING` terbagi menjadi dua kelompok: (i) pencacahan konveyor/TPH pascapanen atau gambar statis, dan (ii) pencacahan brondolan (*loose fruitlets*) di tanah atau tandan saat pemindahan oleh *grabber*.

| `berkas` | Target & Konteks | Platform & Sensor | Paradigma Identitas & Mitigasi Hitung-Ganda | Kelas (`class_granularity`, `num_fruit_classes`) | KPI Verbatim |
|---|---|---|---|---|---|
| `aji2021automatic` | USB (*Unstripped Bunch*) & EFB di konveyor pabrik sawit (PT. Sawit Arum Madani) | `fixed_conveyor_station`, `rgb_monocular` (`single_side_video_sequence`) | `I1_2d_motion_tracking` — *Euclidean centroid tracking* antar-frame video | `C3_occlusion_defect_or_phenology_classes`, 2 kelas (USB vs EFB); `unspecified_multiview_multiclass` | Deteksi rata-rata acc = 82,8% (bunch = 95%); hitung USB acc = 71,5% (total EFB+USB = 77% pada 3 video 5 menit) |
| `shiddiq2023counting` | 117 FFB Tenera bergerak di *bucket conveyor* lab (20 FPS) | `fixed_conveyor_station`, `rgb_monocular` (`single_side_video_sequence`) | `I1_2d_motion_tracking` — *Centroid-based tracker* (ambang jarak `<50 px`, register/update/deregister) | `C0_single_class_aggregate`, 1 kelas (`not_applicable`) | Rata-rata akurasi hitung = 79,35% pada 10 video (mencapai 100% pada 1 video) |
| `daud2022loose` | Brondolan (LF) di tanah (pra-panen) & FFB terangkut *grabber* (panen) | `ground_vehicle_ugv_tractor`, `rgb_monocular` (`single_side_video_sequence`) | `I1_2d_motion_tracking` — Pelacakan pohon di pra-panen; tumpang-tindih kotak *grabber*–FFB saat panen (tanpa pelacakan ID FFB) | `C0_single_class_aggregate`, 1 kelas (`not_applicable`) | LF counting avg acc = 92,65% (10 citra uji, ~200 brondolan); Faster R-CNN FFB mAP@0.5 = 96,6%, grabber = 99,2%, tree = 97,2% |
| `daud2023detection` | Brondolan (LF) di tanah sekitar pangkal batang untuk status siap-panen (RTH/NRTH) | `handheld_smartphone_tripod` (DJI Osmo Pocket 60 FPS), `rgb_monocular` (`single_side_video_sequence`) | `I1_2d_motion_tracking` — Pelacakan pohon kontinu (`f`/`nf` frame) + modus jumlah LF pada `n=15` frame | `C0_single_class_aggregate`, 1 kelas (`not_applicable`) | Tree mAP = 97,79% (YOLOv5); fruitlet mAP = 85,45% (YOLOv4); akurasi klasifikasi RTH = 90,48% (`t=0`) dan 91,34% (`t=3` brondolan) |
| `hamdani2026automated` | Buah individual (*fruitlets*) pada FFB di kebun (539 citra RGB, Kalimantan Timur) | `handheld_smartphone_tripod`, `rgb_monocular` (`single_static_frame`) | `I0_none_single_view` — tidak ada (citra tunggal statis) | `C0_single_class_aggregate`, 1 kelas (`not_applicable`) | YOLOv5s: P = 0,963, R = 0,946, F1 = 0,954, global MAE = 4,96 buah/citra |
| `hidayat2024establishing` | FFB panen di Tempat Pengumpulan Hasil (TPH), PTPN IV (4.257 citra) | `handheld_smartphone_tripod`, `rgb_monocular` (`single_static_frame`) | `I0_none_single_view` — tidak ada (mengandalkan SOP foto sudut 45°–90°, `<30` tandan) | `C1_ripeness_maturity_classes`, 2 kelas (`not_applicable`) | Akurasi klasifikasi/deteksi = 96,56% (YOLOv8n); hitung per kelas dari kotak deteksi tunggal |
| `chotikawanid2025optimizing` | FFB per kelas kematangan pada aplikasi web unggahan citra tunggal | `handheld_smartphone_tripod`, `rgb_monocular` (`single_static_frame`) | `I0_none_single_view` — tidak ada (citra tunggal statis) | `C1_ripeness_maturity_classes`, 3 kelas (`ripe`, `half`, `raw`) | mAP@0.5 = 95,08%, akurasi klasifikasi = 92,55% (YOLOv7, 80% *frozen layers*) |
| `hamzah2025ai` | Brondolan di nampan (*tray*) untuk verifikasi *pick-and-place* robot delta | `robotic_manipulator_harvester`, `rgb_monocular` (`not_applicable_lab`) | `I0_none_single_view` — homografi planar ke ruang kerja robot | `C0_single_class_aggregate`, 1 kelas (`not_applicable`) | mAP@50 = 93,3%, akurasi >85%, *throughput* >50 brondolan/menit, galat pemetaan ±5 mm |
| `prasetyo2020automatic` | FFB pada 100 citra RGB hasil *web scraping* (536 anotasi, 3 tingkat oklusi) | `benchmark_dataset_only`, `rgb_monocular` (`single_static_frame`) | `I0_none_single_view` — tidak ada (citra tunggal statis) | `C0_single_class_aggregate`, 1 kelas (`not_applicable`) | Faster R-CNN (ResNet-50): P = 97%, R = 75%, rata-rata F1 > 0,80 |

*(Catatan verifikasi teks penuh: `hutapea2024palm` mencantumkan kata "Counting" pada judulnya, namun isi teksnya hanya melatih dan menguji deteksi YOLOv8 pada 3 kelas tanpa modul atau metrik pencacahan sehingga dikodekan `P2_OIL_PALM_FFB_NONCOUNT`.)*

### 2. Studi Non-Hitung dengan Multi-View, Video, 3D, Stereo, RGB-D, LiDAR, atau UAV (`P2_OIL_PALM_FFB_NONCOUNT`, n = 16)

| `berkas` | Platform & Sensor | Geometri Pandang & Paradigma | Fokus & Kelas | KPI Verbatim |
|---|---|---|---|---|
| `indriani2026sawitmvc` | `handheld_smartphone_tripod`, `rgb_monocular` | `multi_angle_encirclement` (4 sudut 90° / 8 sudut 45°), `I4_hybrid_2d3d_or_cross_side` | **Dataset SawitMVC**: 3.992 citra dari 953 pohon (DAMIMAS 854, LONSUM 99), 9.823 tandan unik bertautan identitas lintas-sudut; 4 kelas BBC (`B1`–`B4`) | Dataset *benchmark* publik (Zenodo); belum mengevaluasi model hitung otomatis |
| `suharjito2025oil` | `handheld_smartphone_tripod`, `rgb_monocular` | `multi_angle_encirclement` (video multi-sudut), `I0_none_single_view` | Dataset COCO publik (14.503 frame) pohon berdiri Kalimantan Tengah; 5 kelas (`Unripe`, `Underripe`, `Ripe`, `Flower`, `Abnormal`) | Dataset deteksi; tanpa *ground truth* hitung unik per pohon |
| `goh2025outdoor` | `handheld_smartphone_tripod`, `rgbd_active_depth` (Sony 50MP + RealSense D455f) | `single_static_frame`, `I0_none_single_view` | Dataset RGB-D & *point cloud* publik (400 pasangan, 4 lokasi Johor); 2 kelas MPOB | Galat registrasi spasial RGB–depth rata-rata 1,8 cm pada 3 m; kesepakatan penilai 92,5% |
| `warni2026stereo` | `multi_camera_rig_gantry`, `rgb_stereo_multicam` | `fixed_multi_camera_array`, `I3_3d_geometric_registration` | Deteksi & lokalisasi 3D brondolan di tanah via YOLOv8s + *Hungarian matching* stereo + triangulasi | Acc = 94,79%, F1 = 0,972; estimasi jarak MAPE = 0,86%, MAE = 0,62 cm |
| `siong2021combinatorial` | `ground_vehicle_ugv_tractor`, `rgbd_active_depth` | `single_side_video_sequence`, `I3_3d_geometric_registration` | Dual VGG16 RGB+Depth CNN + visual SLAM (RTAB-Map) untuk peta lokasi brondolan di lantai kebun | Lokalisasi navigasi UGV tanpa pencacahan |
| `lai2022real` | `robotic_manipulator_harvester`, `rgbd_active_depth` (RealSense D435) | `single_side_video_sequence`, `I0_none_single_view` | Deteksi FFB matang pada pohon + ROS untuk lengan pemanen | mAP = 87,9%, R = 82%, ~21 FPS |
| `kadir2022analysis` | `ground_vehicle_ugv_tractor`, `rgbd_active_depth` (RealSense) | `single_side_video_sequence`, `I0_none_single_view` | Deteksi FFB di lantai kebun untuk traktor pengumpul otonom (YOLOv4 vs YOLOv4-tiny) | YOLOv4-tiny meningkatkan FPS dibanding YOLOv4 |
| `pamornnak2017automatic` | `fixed_conveyor_station`, `rgbd_active_depth` (Kinect v2.0 RGB+NIR+Depth) | `not_applicable_lab`, `I0_none_single_view` | Integrasi volume (SVIS) & klasifikasi 3 mutu kadar minyak (`L/M/H-Grade`) di konveyor | Acc = 83%, 6 detik/sampel |
| `bin2021development` | `handheld_smartphone_tripod`, `lidar_plus_rgb` (Garmin LiDAR Lite V3) | `not_applicable_lab`, `I0_none_single_view` | Pemindaian intensitas pantulan *point cloud* FFB Virescens pada jarak 100 cm (2 kelas) | Galat *point cloud* 4,3% (unripe) dan 7,3% (ripe) |
| `husin2021distribution` | `handheld_smartphone_tripod`, `lidar_plus_rgb` | `single_static_frame`, `I0_none_single_view` | Klasifikasi 3 kelas kematangan berbasis intensitas LiDAR + peta distribusi | 3 kelas (`under-ripe`, `ripe`, `overripe`) |
| `indrabayu2025cascading` | `uav_drone`, `rgb_monocular` | `aerial_uav_orthomosaic_or_video`, `I0_none_single_view` | Estimasi massa FFB dari citra UAV via YOLOv8-Seg + Random Forest Regression | RMSE = 3,95 / MAE = 2,87 kg (tertutup pelepah); RMSE = 3,91 / MAE = 2,91 kg (terbuka) |
| `junos2022automatic` | `uav_drone`, `rgb_monocular` | `aerial_uav_orthomosaic_or_video`, `I0_none_single_view` | Deteksi brondolan dari citra UAV dengan YOLO termodifikasi | AP = 99,76%, 34,06 ms/citra |
| `zaman2025hybrid` | `uav_drone`, `rgb_monocular` | `aerial_uav_orthomosaic_or_video`, `I0_none_single_view` | Deteksi FFB teroklusi pelepah dari citra UAV dengan YOLOv11-LRM (*Loss Rank Mining*) | mAP50 = 99,2%, mAP50-95 = 85,6% |
| `junior2023video` | `handheld_smartphone_tripod`, `rgb_monocular` | `single_side_video_sequence`, `I0_none_single_view` | Deteksi kematangan FFB berbasis video di kebun dengan YOLOv4-Tiny 3L | mAP = 90,56% (1 kelas), 70,21% (multi-kelas) |
| `japar2024oil` | `robotic_manipulator_harvester`, `rgb_monocular` | `single_side_video_sequence`, `I0_none_single_view` | Deteksi brondolan pada video 4K/1080p dengan *image tiling* + YOLOv4-SPP-Fast | F1 = 91,4% |
| `suharjito2023real` | `handheld_smartphone_tripod`, `rgb_monocular` | `single_side_video_sequence`, `I0_none_single_view` | Grading tumpukan FFB di pabrik secara *real-time* via smartphone Android (YOLOv4 terkuantisasi 16-bit) | +12% mAP dibanding YOLOv4-Tiny |

---

## (c) Fragmentasi Taksonomi Kelas Kematangan FFB (2–7 Kelas & Standar Industri)

Dari 171 studi primer, 136 studi membedakan kelas kematangan/atribut (`C1_ripeness_maturity_classes`: 123; `C4_combined_multiattr`: 13), namun **tidak terdapat konsensus definisi kelas** antarstudi:

| Jumlah Kelas (`num_fruit_classes`) | Jumlah Studi | Contoh Skema & Standar yang Digunakan |
|---|---:|---|
| **0 (tidak dirinci / regresi kontinu)** | 26 | Regresi kadar minyak (*oil content*), FFA, atau DAA kontinu (`cherie2015advance`, `makky2013development`, `makky2021pre`) |
| **1 (agregat / deteksi target tunggal)** | 29 | `C0_single_class_aggregate` (FFB umum, brondolan, atau pose FFB matang) |
| **2 kelas** | 21 | Biner `ripe` vs `unripe` (MPOB biner: `goh2025outdoor`, `fahmi2018oil`, `lai2022real`, `naghipour2024yolo`) atau cacat/normal (`arief2026machine`, `aji2021automatic`, `luo2025computationally`) |
| **3 kelas** | 37 | Skema terbanyak: `{unripe/raw, underripe/half-ripe, ripe}` (`bakar2024color`, `septiarini2019image`, `septiarini2021machine`, `zulkhoiri2024investigation`) atau `{underripe, ripe, overripe}` (`alfatni2014oil`, `bensaeed2014oil`, `zolfagharnassab2022classification`) |
| **4 kelas** | 28 | Standar MPOB 4-tahap `{unripe, underripe, ripe, overripe}` (`azaman2026four`, `chowdhury2024oil`, `chowdhury2025comparative`, `dahlan2026detecting`, `madadum2026lightweight`, `resta2026multimodal`, `usman2026integration`), Fraksi IOPRI (`harmiansyah2024detection`: F00, F1, F3, F4), atau **4 kelas Black Bunch Census (BBC)** berbasis bulan menuju panen (`indriani2026sawitmvc`: `B1 ≤1 bln`, `B2 ~2 bln`, `B3 ~3 bln`, `B4 ~4 bln`) |
| **5 kelas** | 13 | Gabungan kematangan + kondisi (`Damaged, Empty, Overripe, Ripe, Unripe` pada `cindra2025utilization`, `omar2024outdoor`, `rosbi2024machine`; atau `Unripe, Underripe, Ripe, Flower, Abnormal` pada `suharjito2025oil`), atau 5 jendela DAA (`110–200 DAA` pada `fauziah2021thermal`, `melidawati2021non`) |
| **6 kelas** | 13 | Skema pabrik/tumpukan `{unripe, under-ripe, ripe, overripe, empty bunch, abnormal/rotten}` (`alkhowarizmi2026visual`, `gunawan2023palm`, `josdaan2024revolutionizing`, `kiet2025study`, `priyadi2023comparison`, `ramadhani2026similar`, `salim2023hyperparameter`, `suharjito2023annotated`, `wijaya2023superiority`) |
| **7 kelas** | 4 | Skema fraksi terperinci Indonesia `F00, F0, F1, F2, F3, F4, F5` (`astuti2019oil`) atau 7 tingkat kematangan Smart Crane Grabber (`harsawardana2020ai`, `herman2021deep`, `herman2023deep`) |

**Implikasi untuk RQ3 & RQ4:** Fragmentasi antara skema warna pascapanen (2–7 kelas MPOB/IOPRI) dan skema sensus pra-panen berbasis waktu panen (BBC `B1`–`B4` pada `indriani2026sawitmvc`) membuat model deteksi kematangan pascapanen tidak dapat langsung dipakai untuk inventaris tandan pohon berdiri tanpa pemetaan ulang taksonomi dan konsistensi label lintas-sudut.

---

## (d) Kesenjangan Struktural Fisik & Algoritmik Tajuk Kelapa Sawit 360°

1. **Geometri Tajuk Radial 360° & Oklusi Pelepah Berlapis (*Frond Axil Occlusion*):** Berbeda dari dinding buah planar (*trellis*) pada apel atau anggur yang dapat dipindai dari dua sisi lorong, tandan sawit tumbuh melingkar 360° di ketiak pelepah pada ketinggian 3–18 m. Tidak ada satu sudut pandang pun yang mampu melihat seluruh tandan pada satu pohon; pengamatan dari satu sisi melewatkan tandan di sisi berlawanan, sedangkan pengambilan gambar melingkar (4–8 sudut atau video kontinu) memunculkan **duplikasi lintas-sudut** (*cross-view double counting*).
2. **Ketiadaan Algoritma Deduplikasi Lintas-Sudut yang Terevaluasi pada Pohon Berdiri:** Dari 171 studi primer, hanya 4 studi menggunakan pelacakan 2D (`I1`), dan semuanya terbatas pada konveyor pabrik (`aji2021automatic`, `shiddiq2023counting`) atau pelacakan batang/brondolan di tanah (`daud2022loose`, `daud2023detection`). Belum ada satu pun studi empiris dalam korpus yang menguji *tracker* Re-ID (`I2`), registrasi 3D/SfM/SLAM (`I3`), atau pencocokan graf lintas-sudut (`I4`) untuk menghitung jumlah tandan unik per pohon pada dataset seperti `SawitMVC` (`indriani2026sawitmvc`).
3. **Pergeseran Tampilan & Ketidakkonsistenan Kelas Lintas-Sudut:** Pencahayaan tropis di bawah kanopi, bayangan pelepah, serta perbedaan warna sisi pangkal (*basal*) vs ujung (*apical*) tandan (dicatat eksplisit oleh `shiddiq2023counting` dan `azaman2026four`) menyebabkan tandan yang sama berpotensi menerima prediksi kelas kematangan yang berbeda dari dua sudut pandang yang berdekatan. Dalam korpus sawit, **0 studi** mengevaluasi strategi rekonsiliasi label kelas lintas-pandang (`class_consistency_strategy`) secara kuantitatif.
4. **Kesenjangan Validasi Lapangan:** 88,3% studi menggunakan dataset privat dan mayoritas evaluasi hanya mengukur *bounding-box* mAP atau akurasi klasifikasi per citra, bukan galat hitung fisik per pohon (`MAE`/`MAPE` terhadap sensus atau panen fisik). Hanya `indriani2026sawitmvc` yang menyediakan tautan identitas lintas-sudut dan jumlah tandan unik per pohon sebagai *ground truth* terpisah dari deteksi.
