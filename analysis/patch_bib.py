#!/usr/bin/env python3
"""Memperbaiki 12 entri BibTeX inti berdasarkan teks penuh primer di pool/teks/."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIB = ROOT / "manuscript/references.bib"

PATCHES = {
    "daud2023detection": """@article{daud2023detection,
  author = {Daud, M. M. and Kadim, Z. and Woon, H. H.},
  title = {Detection and Counting of Oil Palm Loose Fruitlets for Ripeness Determination},
  year = {2023},
  journal = {{IAENG} International Journal of Computer Science},
  volume = {50},
  number = {4},
  pages = {IJCS\_50\_4\_06},
}""",
    "prasetyo2020automatic": """@article{prasetyo2020automatic,
  author = {Prasetyo, Novian Adi and Pranowo and Santoso, Albertus Joko},
  title = {Automatic Detection and Calculation of Palm Oil Fresh Fruit Bunches using Faster {R-CNN}},
  year = {2020},
  journal = {International Journal of Applied Science and Engineering},
  volume = {17},
  number = {2},
  pages = {121--134},
  doi = {10.6703/ijase.202006\_17(2).121},
}""",
    "herman2023deep": """@article{herman2023deep,
  author = {Herman and Susanto, Albert and Cenggoro, Tjeng Wawan and Ariansyah, Dedy and Pardamean, Bens},
  title = {Deep Learning with Auxiliary Learning Attention Mechanism for Oil Palm Fruit Image Ripeness Classification},
  year = {2023},
  journal = {{ICIC} Express Letters},
  volume = {17},
  number = {12},
  pages = {1303--1310},
  doi = {10.24507/icicel.17.12.1303},
}""",
    "li2022bevformer": """@inproceedings{li2022bevformer,
  author = {Li, Zhiqi and Wang, Wenhai and Li, Hongyang and Xie, Enze and Sima, Chonghao and Lu, Tong and Qiao, Yu and Dai, Jifeng},
  title = {{BEVFormer}: Learning Bird's-Eye-View Representation from Multi-Camera Images via Spatiotemporal Transformers},
  year = {2022},
  booktitle = {Proceedings of the European Conference on Computer Vision (ECCV)},
  pages = {1--18},
  doi = {10.1007/978-3-031-20077-9\_1},
}""",
    "liu2023bevfusion": """@inproceedings{liu2023bevfusion,
  author = {Liu, Zhijian and Tang, Haotian and Amini, Alexander and Yang, Xinyu and Mao, Huizi and Rus, Daniela L. and Han, Song},
  title = {{BEVFusion}: Multi-Task Multi-Sensor Fusion with Unified Bird's-Eye View Representation},
  year = {2023},
  booktitle = {Proceedings of the IEEE International Conference on Robotics and Automation (ICRA)},
  pages = {2774--2781},
  doi = {10.1109/icra48891.2023.10160968},
}""",
    "lin2025depthanything3": """@misc{lin2025depthanything3,
  author = {Lin, Haotong and Chen, Sili and Liew, Jun Hao and Chen, Donny Y. and Li, Zhenyu and Shi, Guang and Feng, Jiashi and Kang, Bingyi},
  title = {{Depth Anything} 3: Recovering the Visual Space from Any Views},
  year = {2025},
  howpublished = {arXiv preprint arXiv:2511.10647},
  doi = {10.48550/arxiv.2511.10647},
}""",
    "yin2023metric3d": """@inproceedings{yin2023metric3d,
  author = {Yin, Wei and Zhang, Chi and Chen, Hao and Cai, Zhipeng and Yu, Gang and Wang, Kaixuan and Chen, Xiaozhi and Shen, Chunhua},
  title = {{Metric3D}: Towards Zero-shot Metric {3D} Prediction from a Single Image},
  year = {2023},
  booktitle = {Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV)},
  pages = {9043--9053},
  doi = {10.1109/iccv51070.2023.00830},
}""",
    "bhat2023zoedepth": """@misc{bhat2023zoedepth,
  author = {Bhat, Shariq Farooq and Birkl, Reiner and Wofk, Diana and Wonka, Peter and M{\\"u}ller, Matthias},
  title = {{ZoeDepth}: Zero-shot Transfer by Combining Relative and Metric Depth},
  year = {2023},
  howpublished = {arXiv preprint arXiv:2302.12288},
  doi = {10.48550/arxiv.2302.12288},
}""",
    "wen2024foundationpose": """@inproceedings{wen2024foundationpose,
  author = {Wen, Bowen and Yang, Wei and Kautz, Jan and Birchfield, Stan},
  title = {{FoundationPose}: Unified {6D} Pose Estimation and Tracking of Novel Objects},
  year = {2024},
  booktitle = {Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)},
  pages = {17868--17879},
  doi = {10.1109/cvpr52733.2024.01692},
}""",
    "cheng2024yoloworld": """@inproceedings{cheng2024yoloworld,
  author = {Cheng, Tianheng and Song, Lin and Ge, Yixiao and Liu, Wenyu and Wang, Xinggang and Shan, Ying},
  title = {{YOLO-World}: Real-Time Open-Vocabulary Object Detection},
  year = {2024},
  booktitle = {Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)},
  pages = {16901--16911},
  doi = {10.1109/cvpr52733.2024.01599},
}""",
    "wang2024yolov10": """@inproceedings{wang2024yolov10,
  author = {Wang, Ao and Chen, Hui and Liu, Lihao and Chen, Kai and Lin, Zijia and Han, Jungong and Ding, Guiguang},
  title = {{YOLOv10}: Real-Time End-to-End Object Detection},
  year = {2024},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)},
  volume = {37},
  doi = {10.48550/arxiv.2405.14458},
}""",
    "robinson2025rfdetr": """@inproceedings{robinson2025rfdetr,
  author = {Robinson, Isaac and Robicheaux, Peter and Popov, Matvei and Ramanan, Deva and Peri, Neehar},
  title = {{RF-DETR}: Neural Architecture Search for Real-Time Detection Transformers},
  year = {2026},
  booktitle = {Proceedings of the International Conference on Learning Representations (ICLR)},
  doi = {10.48550/arxiv.2511.09554},
}""",
}

text = BIB.read_text(encoding="utf-8")
blocks = text.split("\n\n")
out = []
replaced = 0
for b in blocks:
    m = re.match(r"@\w+\{([^,]+),", b.strip())
    if m and m.group(1) in PATCHES:
        out.append(PATCHES[m.group(1)])
        replaced += 1
    else:
        out.append(b)

BIB.write_text("\n\n".join(out), encoding="utf-8")
print(f"Patched {replaced}/{len(PATCHES)} BibTeX entries cleanly.")
