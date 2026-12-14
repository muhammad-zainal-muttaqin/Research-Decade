# Memo Audit Sistematis Shard 4: Tinjauan Pertanian, Blok Bangunan Transfer CV, dan Metodologi Pemetaan

**Berkas Sumber**: `analysis/shards/shard4_reviews_cv_method.jsonl` (399 dokumen)  
**Berkas Hasil Coding**: `analysis/coded/worker_reviews.jsonl` (399/399 valid; `VALIDATION PASSED`)

---

## Ringkasan Distribusi Shard 4

| Peran Korpus (`corpus_role`) | Jumlah | Persentase | Catatan Utama |
|---|---:|---:|---|
| `FOUNDATIONAL_CV_TRANSFER` | 193 | 48.4% | Blok bangunan CV umum lintas 6 lapisan teknis (`depth_rgbd_fusion`=87, `detector_segmenter`=53, `tracking_reid`=21, `3d_recon_slam_nerf_3dgs`=19, `multiview_multicam`=10, `object_crowd_counting`=3) |
| `SECONDARY_REVIEW_AGRI` | 112 | 28.1% | 76 `narrative_review`, 31 `systematic_review`, 3 `bibliometric_review`, 2 `scoping_review` |
| `SECONDARY_REVIEW_CV` | 51 | 12.8% | Survei CV umum (MOT, Re-ID, multi-camera, SLAM/SfM/3DGS, MDE, YOLO, crowd counting) |
| `EXCLUDED` | 26 | 6.5% | 15 `EC1_non_fruit_or_non_agri` (medis, helm, baja, gulma, penyakit daun, padi-gandum, navigasi mesin, *tree crown* kelapa sawit); 11 `EC3_no_empirical_eval_or_non_english` (9 berbahasa Mandarin, 2 non-empiris/desain) |
| `METHODOLOGY_REVIEW` | 14 | 3.5% | Panduan PRISMA, PRISMA-ScR, *scoping*, *snowballing*, SLR/B-SLR/MLR |
| `P1_COUNTING` (mis-routed) | 3 | 0.8% | Studi empiris primer yang salah klasifikasi di metadata/triage: `ge2022three` (apel 3D SfM), `naftali2024palm` (FFB kelapa sawit YOLOv8s Depthwise), `neethi2023intelligent` (mangga) |
| **Total** | **399** | **100.0%** | **Seluruh 399 berkas tervalidasi tanpa galat** |

### Temuan Kesenjangan Kuantitatif pada 112 Tinjauan Pertanian (`SECONDARY_REVIEW_AGRI`)
- **Identitas Lintas-Sudut Pandang (`covers_cross_view_identity`)**: `central_focus` = **0/112 (0.0%)**, `partial_subsection` = 13/112 (11.6%), `brief_mention` = 41/112 (36.6%), `none` = 58/112 (51.8%).
- **Inventaris Berbasis Kelas (`covers_class_wise_inventory`)**: `central_focus` = **0/112 (0.0%)**, `partial_subsection` = 28/112 (25.0%, umumnya klasifikasi kematangan/ukuran tanpa rekonsiliasi identitas lintas-sudut pandang), `brief_mention` = 30/112 (26.8%), `none` = 54/112 (48.2%).
- **Cakupan TBS Kelapa Sawit (`covers_oil_palm_ffb`)**: `dedicated` = 15/112 (13.4%), `mention` = 17/112 (15.2%), `none` = 80/112 (71.4%). Seluruh 15 tinjauan khusus kelapa sawit berfokus pada *ripeness grading* atau robot pemanen, bukan inventaris hitung TBS lintas-sudut pandang.

---

## (a) Matriks Komparatif 25 Tinjauan Pertanian Paling Relevan (`SECONDARY_REVIEW_AGRI`)

| No | `berkas` | Tahun | Jurnal | Tipe Tinjauan | Jumlah Studi | Identitas Lintas-View | Inventaris Per-Kelas | TBS Kelapa Sawit | Kesenjangan Spesifik |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `anderson2021technologies` | 2021 | *Agronomy* | `narrative_review` | — | `partial_subsection` | `brief_mention` | `none` | Membahas *dual/multi-view* dan *double-counting* buah pohon, tetapi tidak membahas rekonsiliasi label kelas lintas-view atau TBS sawit. |
| 2 | `he2022fruit` | 2022 | *COMPAG* | `narrative_review` | — | `partial_subsection` | `brief_mention` | `none` | Mentabulasi *multi-view*, *optical flow*, dan Bayesian MOT untuk hitung buah kebun (2010–2021), tanpa taksonomi konsistensi kelas atau sawit. |
| 3 | `koirala2019deepb` | 2019 | *COMPAG* | `narrative_review` | — | `partial_subsection` | `none` | `none` | Mengulas DL untuk deteksi & estimasi hasil buah serta pelacakan video + SfM anti-*double counting*, tetapi pra-era ByteTrack/3DGS dan hanya *single-class*. |
| 4 | `gongal2015sensors` | 2015 | *COMPAG* | `narrative_review` | — | `brief_mention` | `none` | `none` | Tinjauan klasik sensor dan visi mesin lokalisasi buah kebun (apel, pir, jeruk), sebelum era *deep tracking* dan inventaris multi-kelas. |
| 5 | `huang2023survey` | 2023 | *COMPAG* | `systematic_review` | 45 | `none` | `none` | `none` | Fokus pada deteksi 2D berbasis DL untuk *crop/fruit counting* (2019–2023), tidak memetakan identitas lintas-view maupun konsistensi kelas. |
| 6 | `liu2026shaping` | 2027 | *COMPAG* | `systematic_review` | 273 | `brief_mention` | `none` | `none` | Fokus prediksi hasil jeruk multi-modal (2005–2026); hanya menyinggung *fruit counting/tracking* di bawah oklusi tanpa analisis ruang desain identitas. |
| 7 | `liu2026lidar` | 2026 | *COMPAG* | `bibliometric_review` | 288 | `partial_subsection` | `none` | `mention` | Fokus LiDAR dan SLAM untuk struktur kanopi tanaman tahunan (menyebut tinggi pohon sawit), bukan asosiasi identitas buah/TBS per kelas. |
| 8 | `wang2026image` | 2026 | *COMPAG* | `narrative_review` | — | `partial_subsection` | `none` | `none` | Mengulas rekonstruksi 3D berbasis citra (SfM, MVS, NeRF, 3DGS) untuk *smart farming*, tanpa sintesis penghitungan inventaris per kelas. |
| 9 | `li2025process` | 2025 | *COMPAG* | `narrative_review` | — | `partial_subsection` | `none` | `none` | Mengulas alur rekonstruksi 3D buah (MVS/SfM/RGB-D hingga NeRF/3DGS), tidak menelaah metrik MOT/Re-ID atau rekonsiliasi kelas lintas-view. |
| 10 | `chang2026ai` | 2026 | *Smart Agric. Technol.* | `systematic_review` | 381 | `partial_subsection` | `brief_mention` | `none` | Tinjauan PRISMA *point cloud* 3D untuk fenotiping tanaman (2017–2025, menyebut PFuji-Size), bukan tinjauan inventaris hitung buah multi-view. |
| 11 | `miranda2023fruit` | 2023 | *Postharvest Biol. Technol.* | `narrative_review` | — | `partial_subsection` | `partial_subsection` | `none` | Fokus pada *fruit sizing* (dan sedikit kematangan) berbasis AI; membahas SfM/multi-view anti-*double counting*, tetapi bukan inventaris kelas atau sawit. |
| 12 | `neupane2023fruit` | 2023 | *Sensors* | `narrative_review` | — | `brief_mention` | `partial_subsection` | `none` | Fokus pada pengukuran ukuran buah di kebun (kaliber hingga *depth*/SfM), tidak memetakan pelacakan lintas-sudut pandang atau kematangan. |
| 13 | `magalhaes2022active` | 2022 | *J. Intell. Robot. Syst.* | `systematic_review` | 195 | `partial_subsection` | `none` | `none` | Fokus *active perception* & *multi-viewpoint* untuk robot pemanen buah, bukan untuk inventaris pohon/blok atau kelas kematangan. |
| 14 | `rong2026research` | 2026 | *Front. Plant Sci.* | `systematic_review` | — | `partial_subsection` | `brief_mention` | `none` | Tinjauan PRISMA estimasi hasil kebun multi-sensor; menyinggung *multi-view* dan *tracking*, tanpa taksonomi identitas dan strategi konsistensi kelas. |
| 15 | `ye2026advances` | 2026 | *Appl. Sci.* | `narrative_review` | — | `partial_subsection` | `none` | `none` | Fokus visi stereo binokular 3D di pertanian, tidak membahas asosiasi identitas video lintas-sisi atau inventaris multi-kelas. |
| 16 | `ye2026advancesb` | 2026 | *Appl. Sci.* | `narrative_review` | — | `partial_subsection` | `none` | `none` | Mengulas persepsi, SLAM, dan kolaborasi multi-robot untuk robot kebun, berorientasi pada manipulasi panen dan navigasi. |
| 17 | `pugazhendi2026advances` | 2026 | *Smart Agric. Technol.* | `systematic_review` | 114 | `brief_mention` | `brief_mention` | `mention` | Bibliometrik (620) & SLR (114) deteksi buah berbasis YOLO (2020–2025); berfokus pada deteksi 2D *single-frame*, tidak mendalami asosiasi 3D/MOT. |
| 18 | `ma2026frontiers` | 2026 | *COMPAG* | `narrative_review` | 270 | `brief_mention` | `brief_mention` | `mention` | Survei luas analisis citra buah & sayur (>270 studi); tidak membangun ruang desain untuk identitas lintas-view dan kopling kelas. |
| 19 | `darwin2021recognition` | 2021 | *Agronomy* | `narrative_review` | — | `brief_mention` | `none` | `none` | Mengulas pengenalan bunga/hasil berbasis DL; menyinggung konversi jejak 2D ke 3D untuk cegah *double counting*, tetapi dangkal. |
| 20 | `maheswari2021intelligent` | 2021 | *Front. Plant Sci.* | `narrative_review` | — | `brief_mention` | `none` | `none` | Fokus pada segmentasi semantik DL untuk estimasi hasil buah; tidak mengulas registrasi 3D atau klasifikasi multi-kelas lintas-view. |
| 21 | `goh2025fresh` | 2025 | *Food Bioprocess Technol.* | `narrative_review` | — | `none` | `partial_subsection` | `dedicated` | Khusus klasifikasi kematangan TBS kelapa sawit (spektroskopi, LiDAR, CV); tidak membahas penghitungan inventaris atau pelacakan lintas-sudut pandang. |
| 22 | `syahputra2026deep` | 2026 | *Trends in Sciences* | `narrative_review` | — | `none` | `partial_subsection` | `dedicated` | Khusus *ripeness grading* TBS kelapa sawit berbasis CNN/YOLO; mencatat perlunya sistem multi-kamera, tetapi belum mengulas identitas lintas-view. |
| 23 | `lai2023oil` | 2023 | *Agriculture* | `systematic_review` | 51 | `none` | `partial_subsection` | `dedicated` | Tinjauan sistematis 51 studi deteksi kematangan TBS kelapa sawit (2012–2022); fokus pada kelayakan *single-frame* CV+DL. |
| 24 | `ahmed2023review` | 2023 | *J. Oil Palm Res.* | `narrative_review` | — | `none` | `partial_subsection` | `dedicated` | Mengulas teknik non-destruktif kematangan TBS kelapa sawit, tanpa komponen penghitungan atau rekonsiliasi 360° mahkota sawit. |
| 25 | `hao2024autonomous` | 2024 | *J. Oil Palm Res.* | `narrative_review` | — | `none` | `brief_mention` | `dedicated` | Fokus robot pemanen kelapa sawit (pemanjatan pohon, pemotongan, kematangan, navigasi), bukan inventaris hitung TBS berbasis citra. |

---

## (b) Katalog Blok Bangunan Transfer CV & Survei CV (`FOUNDATIONAL_CV_TRANSFER` & `SECONDARY_REVIEW_CV`)

Berikut 35+ blok bangunan inti dari korpus CV umum yang dipetakan ke dalam 6 lapisan teknis Ruang Desain (*Design Space*) serta survei CV kuncinya:

### 1. Lapisan Detektor & Segmenter (`detector_segmenter` — total 53 studi)
- **Keluarga YOLO**: `redmon2016yolo` (YOLOv1, 2016), `bochkovskiy2020yolov4` (YOLOv4, 2020), `ge2021yolox` (YOLOX *anchor-free*, 2021 — basis detektor ByteTrack), `wang2023yolov7` (YOLOv7 E-ELAN, 2023), `wang2024yolov10` (YOLOv10 NMS-free, 2024), `sapkota2025yolo26` (YOLO26 *edge*, 2025), `cheng2024yoloworld` (YOLO-World *open-vocabulary*, 2024).
- **Two-Stage & Instance Segmentation**: `ren2017fasterrcnn` (Faster R-CNN, 2017), `he2017maskrcnn` (Mask R-CNN, 2017).
- **Transformer & Foundation Segmentation**: `carion2020end` (DETR, 2020), `zhu2021deformabledetr` (Deformable DETR, 2021), `zhao2024detrs` (RT-DETR, 2024), `robinson2025rfdetr` (RF-DETR NAS, 2025), `kirillov2023segment` (SAM, 2023), `ravi2025sam` (SAM 2 video *streaming memory*, 2025).

### 2. Lapisan Pelacakan & Re-ID (`tracking_reid` — total 21 studi)
- **Motion/IoU MOT**: `bewley2016simple` (SORT, 2016), `zhang2022bytetrack` (ByteTrack *two-stage box association*, 2022), `cao2023observation` (OC-SORT *observation-centric*, 2023).
- **Appearance / Re-ID & Joint MOT**: `wojke2017simple` (DeepSORT, 2017), `du2023strongsort` (StrongSORT + AFLink + GSI, 2023), `zhang2021fairmot` (FairMOT, 2021), `luo2019bag` (BoT Re-ID strong baseline, 2019), `he2021transreid` (TransReID, 2021).
- **End-to-End Transformer & 3D MOT / Metrik**: `meinhardt2022trackformer` (TrackFormer, 2022), `zeng2022motr` (MOTR, 2022), `weng20203d` (AB3DMOT 3D Kalman + metrik 3D MOT, 2020), `luiten2021hota` (HOTA metric, 2021).

### 3. Lapisan Multi-View & Multi-Kamera (`multiview_multicam` — total 10 studi)
- **Benchmark Multi-Kamera**: `chavdarova2018wildtrack` (WILDTRACK 7-camera, 2018), `ristani2016performance` (DukeMTMC + metrik IDF1, 2016), `tang2019cityflow` (CityFlow 40-camera MTMC, 2019).
- **Fusi Multi-Kamera BEV & 3D Queries**: `wang2021detr3d` (DETR3D 3D-to-2D queries, 2021), `li2022bevformer` (BEVFormer spatiotemporal transformer, 2022), `liu2023bevfusion` (BEVFusion unified BEV, 2023).

### 4. Lapisan Kedalaman & Fusi RGB-D (`depth_rgbd_fusion` — total 87 studi)
- **Zero-Shot & Metric Monocular Depth Estimation (MDE)**: `ranftl2022midas` (MiDaS, 2022), `bhat2023zoedepth` (ZoeDepth metric transfer, 2023), `yin2023metric3d` (Metric3D canonical camera space, 2023), `yang2024depth` (Depth Anything, 2024), `yang2024depthanythingv2` (Depth Anything V2, 2024), `lin2025depthanything3` (Depth Anything 3 any-view depth-ray, 2025), `ke2024marigold` (Marigold diffusion depth, 2024).
- **Fusi RGB-D / Point-Cloud**: `qi2018frustum` (Frustum PointNets, 2018), `bai2022transfusion` (TransFusion LiDAR-camera transformer, 2022), `vora2020pointpainting` (PointPainting sequential semantic fusion, 2020).

### 5. Lapisan Rekonstruksi 3D, SLAM, NeRF & 3DGS (`3d_recon_slam_nerf_3dgs` — total 19 studi)
- **Visual & Dynamic SLAM**: `murartal2015orb` (ORB-SLAM, 2015), `murartal2017orb` (ORB-SLAM2 monocular/stereo/RGB-D, 2017), `campos2021orb` (ORB-SLAM3 visual-inertial multimap, 2021), `teed2021droid` (DROID-SLAM dense BA, 2021), `bescos2021dynaslam` (DynaSLAM II tightly-coupled MOT+SLAM, 2021).
- **SfM, MVS, NeRF & 3DGS**: `schonberger2016structure` (COLMAP SfM, 2016), `schonberger2016pixelwise` (COLMAP MVS, 2016), `mildenhall2020nerf` (NeRF, 2020), `kerbl20233d` (3D Gaussian Splatting, 2023), `wen2024foundationpose` (FoundationPose 6D pose & tracking, 2024).

### 6. Lapisan Penghitungan Objek & Kerumunan (`object_crowd_counting` — total 3 studi)
- `zhang2016single` (MCNN multi-column density map, 2016), `onororubio2016perspective` (Counting CNN / Hydra CNN, 2016), `hsieh2017drone` (LPN + CARPK drone object counting, 2017).

### 7. Survei CV Kunci (`cv_survey` — total 51 studi)
- `adzemovic2026deep` (DL MOT survey, 2026), `luo2021multiple` (MOT literature review, 2021), `ye2022deep` (TPAMI Re-ID survey, 2022), `munsif2026multi` (MVMC connected vision survey, 2026), `kanso2025semantic` (Semantic SLAM survey, 2025), `liu2025survey` (SfM to NeRF & 3DGS survey, 2025), `wang2026industrial` (Industrial object counting to open-world CAC survey, 2026).

---

## (c) Detail Bibliografis & Prinsip 14 Makalah Metodologi Tinjauan (`METHODOLOGY_REVIEW`)

| No | `berkas` | Penulis & Tahun | Jurnal / Prosiding | DOI | Prinsip Metodologis Utama untuk Bagian 2 Naskah |
|---|---|---|---|---|---|
| 1 | `page2021prisma` | Page et al. (2021) | *BMJ* | `10.1136/bmj.n71` | Pernyataan PRISMA 2020 (27 item ceklis & diagram alir identifikasi–skrining–inklusi yang transparan). |
| 2 | `page2021elaboration` | Page et al. (2021) | *BMJ* | `10.1136/bmj.n160` | Penjelasan dan elaborasi rinci PRISMA 2020 untuk pelaporan pencarian, ekstraksi data, dan sintesis. |
| 3 | `tricco2018prismascr` | Tricco et al. (2018) | *Annals of Internal Medicine* | `10.7326/m18-0850` | Ekstensi PRISMA-ScR (22 item) khusus untuk *scoping* dan *systematic mapping review* guna memetakan ruang lingkup bukti dan kesenjangan. |
| 4 | `arksey2005scoping` | Arksey & O'Malley (2005) | *Int. J. Soc. Res. Methodol.* | `10.1080/1364557032000119616` | Kerangka kerja 5 tahap (+ konsultasi opsional) studi *scoping* yang membedakannya dari tinjauan sistematis sempit. |
| 5 | `wohlin2014snowballing` | Wohlin (2014) | *Proc. EASE 2014* | `10.1145/2601248.2601268` | Panduan baku *backward* dan *forward snowballing* dari himpunan benih primer untuk melengkapi pencarian basis data. |
| 6 | `wohlin2020update` | Wohlin et al. (2020) | *Inf. Softw. Technol.* | `10.1016/j.infsof.2020.106366` | Protokol pembaruan SLR secara efisien melalui satu iterasi *forward snowballing* pada Google Scholar dari studi primer benih. |
| 7 | `sauer2023sixsteps` | Sauer & Seuring (2023) | *Rev. Manag. Sci.* | `10.1007/s11846-023-00668-3` | Kerangka 6 langkah dan 14 keputusan eksplisit SLR untuk menjamin replikabilitas dan koherensi sintesis. |
| 8 | `kraus2022` | Kraus et al. (2022) | *Rev. Manag. Sci.* | `10.1007/s11846-022-00588-8` | Panduan pragmatis tinjauan pustaka sebagai studi independen mandiri yang menghindari tumpang-tindih nomenklatur. |
| 9 | `marzi2025bslr` | Marzi et al. (2025) | *Int. J. Manag. Rev.* | `10.1111/ijmr.12381` | Panduan 10 langkah *Bibliometric-Systematic Literature Review* (B-SLR) yang menggabungkan pemetaan bibliometrik, SLR, dan pengembangan kerangka/teori. |
| 10 | `garousi2019mlr` | Garousi et al. (2019) | *Inf. Softw. Technol.* | `10.1016/j.infsof.2018.09.006` | Panduan *Multivocal Literature Review* (MLR) untuk mengintegrasikan literatur abu-abu (*preprint*/industri) secara terkontrol. |
| 11 | `kunisch2023` | Kunisch et al. (2023) | *Organ. Res. Methods* | `10.1177/10944281221127292` | Penyelarasan antara tujuan tinjauan (*review purpose*), kriteria ketelitian (*rigor*), dan metode sintesis ilmiah. |
| 12 | `breslin2023miner` | Breslin & Gatrell (2023) | *Organ. Res. Methods* | `10.1177/1094428120943288` | Kontinum *miner–prospector* (8 strategi) untuk membangun kontribusi konseptual lintas batas disiplin (mendukung transfer CV ke pertanian). |
| 13 | `baumeister1997` | Baumeister & Leary (1997) | *Rev. Gen. Psychol.* | `10.1037/1089-2680.1.3.311` | Panduan penulisan tinjauan naratif yang menghindari sekadar ringkasan deskriptif dan mensyaratkan sintesis kesimpulan berbasis bukti. |
| 14 | `vanwee2016howto` | van Wee & Banister (2016) | *Transport Reviews* | `10.1080/01441647.2015.1065456` | Prinsip *value-added synthesis*, pelaporan seleksi studi yang transparan, dan struktur penyajian makalah tinjauan. |
