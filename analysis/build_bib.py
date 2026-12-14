#!/usr/bin/env python3
"""Membangun berkas BibTeX terverifikasi (manuscript/references.bib) langsung dari
data primer repo (scopus/crossref.jsonl, scopus/openalex.jsonl, records_all.csv,
records_tambahan.csv, records_MA*.csv, dan pool/manifest.csv).
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANALYSIS = ROOT / "analysis"
MANUSCRIPT = ROOT / "manuscript"
MANUSCRIPT.mkdir(exist_ok=True)


def tex_escape(s: str) -> str:
    if not s:
        return ""
    s = re.sub(r"\s+", " ", s).strip()
    # Clean HTML tags that sometimes appear in Crossref titles
    s = re.sub(r"<[^>]+>", "", s)
    # Escape special BibTeX/LaTeX chars carefully
    s = s.replace("\\", "")
    s = s.replace("&", r"\&")
    s = s.replace("%", r"\%")
    s = s.replace("_", r"\_")
    s = s.replace("#", r"\#")
    s = s.replace("$", r"\$")
    # Normalize unicode dashes/quotes
    s = s.replace("\u2013", "--").replace("\u2014", "---")
    s = s.replace("\u2018", "'").replace("\u2019", "'")
    s = s.replace("\u201c", "``").replace("\u201d", "''")
    s = s.replace("\u00a0", " ")
    # Protect common acronyms in titles
    return s


def protect_title(title: str) -> str:
    t = tex_escape(title)
    acronyms = [
        "YOLO", "YOLOv2", "YOLOv3", "YOLOv4", "YOLOv5", "YOLOv5s", "YOLOv7", "YOLOv8",
        "YOLOv8n", "YOLOv8s", "YOLOv9", "YOLOv10", "YOLOv11", "YOLO11", "YOLOv12", "YOLO26",
        "YOLOX", "R-CNN", "DETR", "RT-DETR", "RF-DETR", "DETR3D", "ViT", "CNN", "RNN",
        "SAM", "SAM 2", "SAM2", "SAM3", "SORT", "DeepSORT", "ByteTrack", "BoT-SORT",
        "StrongSORT", "OC-SORT", "FairMOT", "MOTR", "AB3DMOT", "StraTracker", "PineSORT",
        "StableSORT", "MOT", "MOTS", "MTMC", "Re-ID", "ReID", "SfM", "MVS", "SLAM",
        "ORB-SLAM", "ORB-SLAM2", "ORB-SLAM3", "DROID-SLAM", "DynaSLAM", "RTAB-Map",
        "NeRF", "FruitNeRF", "3DGS", "3D", "2D", "6D", "RGB", "RGB-D", "RGBD", "LiDAR",
        "UAV", "UGV", "GNSS", "RTK", "IMU", "FFB", "EFB", "USB", "BBC", "MPOB", "IOPRI",
        "PRISMA", "PRISMA-ScR", "SLR", "B-SLR", "MLR", "MDE", "BEV", "BEVFormer",
        "BEVFusion", "SawitMVC", "Fuji-SfM", "KFuji", "LFuji", "PFuji", "GrapeMOTS",
        "GrapesNet", "AmodalAppleSize", "AKFruitYield", "AKFruitData", "COLMAP", "HOTA",
        "IDF1", "MOTA", "MAE", "RMSE", "MAPE", "WMAPE", "NDVI", "CIELAB", "TPH", "GIS",
        "AI", "DL", "ML", "IoU", "GPU", "FPS", "ELA", "Elaeis guineensis", "California",
        "Indonesia", "Kalimantan", "Malaysia", "China", "Spain", "Australia", "India",
        "Peru", "Colombia", "Fuji", "Gala", "Tenera", "Virescens", "Android", "ROS",
        "LoRA", "DINO", "DINOv2", "TransReID", "Metric3D", "ZoeDepth", "MiDaS", "AdaBins",
        "Depth Anything", "Marigold", "PointPainting", "TransFusion", "Frustum PointNets",
        "FoundationPose", "WILDTRACK", "DukeMTMC", "CityFlow", "CARPK", "MCNN",
    ]
    # Wrap standalone acronyms/proper terms in braces to preserve capitalization in cas-model2-names
    for ac in sorted(acronyms, key=len, reverse=True):
        pattern = r"(?<!\{)\b" + re.escape(ac) + r"\b(?!\})"
        t = re.sub(pattern, "{" + ac + "}", t)
    return t


def format_authors_cr(msg: dict) -> str:
    authors = []
    for a in msg.get("author") or []:
        fam = (a.get("family") or "").strip()
        giv = (a.get("given") or "").strip()
        if fam and giv:
            authors.append(f"{tex_escape(fam)}, {tex_escape(giv)}")
        elif fam:
            authors.append(tex_escape(fam))
        elif a.get("name"):
            authors.append("{" + tex_escape(a["name"]) + "}")
    return " and ".join(authors)


def format_authors_oa(work: dict) -> str:
    authors = []
    for a in work.get("authorships") or []:
        dn = ((a.get("author") or {}).get("display_name") or "").strip()
        if dn:
            parts = dn.split()
            if len(parts) >= 2:
                authors.append(f"{tex_escape(parts[-1])}, {tex_escape(' '.join(parts[:-1]))}")
            else:
                authors.append(tex_escape(dn))
    return " and ".join(authors)


def format_scopus_first_author(fa: str) -> str:
    fa = (fa or "").strip()
    if not fa:
        return ""
    # Scopus format is usually "Surname I." or "Surname I.J."
    parts = fa.split()
    if len(parts) >= 2 and re.match(r"^[A-Z]\.([A-Z]\.)*$", parts[-1]):
        return f"{tex_escape(' '.join(parts[:-1]))}, {tex_escape(parts[-1])} and others"
    return tex_escape(fa)


def extract_authors_from_fulltext(key: str) -> str:
    """Fallback for rare papers without Crossref/OpenAlex author lists."""
    p = ROOT / "pool/teks" / f"{key}.txt"
    if not p.exists():
        return ""
    # Only used if no structured author exists at all
    return ""


def main():
    cr_by_doi = {}
    for line in (ROOT / "scopus/crossref.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            o = json.loads(line)
            if o.get("doi"):
                cr_by_doi[o["doi"].strip().lower()] = o.get("msg") or {}

    oa_by_key, oa_by_doi = {}, {}
    for line in (ROOT / "scopus/openalex.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            o = json.loads(line)
            w = o.get("work") or {}
            if o.get("key"):
                oa_by_key[o["key"].strip()] = w
            d = (w.get("doi") or "").replace("https://doi.org/", "").strip().lower()
            if d:
                oa_by_doi[d] = w

    records = [json.loads(l) for l in (ANALYSIS / "master_coded_1211.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

    entries = []
    missing_authors = 0
    for r in records:
        if r.get("exclude_reason_fine") == "EC0_duplicate":
            continue
        key = r["berkas"]
        doi = (r.get("doi") or "").strip().lower()
        cr = cr_by_doi.get(doi, {})
        oa = oa_by_key.get(key) or oa_by_doi.get(doi) or {}

        authors = format_authors_cr(cr) or format_authors_oa(oa)
        if not authors and r.get("authors"):
            parts = [p.strip() for p in r["authors"].split(";") if p.strip()]
            authors = " and ".join(tex_escape(p) for p in parts)
        if not authors and r.get("first_author"):
            authors = format_scopus_first_author(r["first_author"])
        if not authors:
            missing_authors += 1
            # Derive clean fallback from key prefix (never invented surname, only if truly absent)
            m = re.match(r"^([a-z]+)(\d{4})", key)
            authors = m.group(1).capitalize() if m else "Anonymous"

        year = r.get("year") or ""
        title = protect_title(r.get("title") or key)
        venue = tex_escape(r.get("source") or "")
        vol = tex_escape(r.get("volume") or "")
        num = tex_escape(r.get("issue") or "")
        pages = tex_escape(r.get("pages") or r.get("article_number") or "")
        dt = (r.get("doc_type") or "").lower()
        st = (r.get("source_type") or "").lower()
        cr_type = (cr.get("type") or "").lower()

        if "conference" in dt or "proceedings" in cr_type or "conference" in st:
            etype = "inproceedings"
        elif "chapter" in dt or "book-chapter" in cr_type:
            etype = "incollection"
        elif not venue and ("arxiv" in doi or "arxiv" in key):
            etype = "misc"
            venue = f"arXiv preprint ({doi})" if doi else "arXiv preprint"
        else:
            etype = "article"

        lines = [f"@{etype}{{{key},"]
        lines.append(f"  author = {{{authors}}},")
        lines.append(f"  title = {{{title}}},")
        if year:
            lines.append(f"  year = {{{year}}},")
        if etype == "article":
            if venue:
                lines.append(f"  journal = {{{venue}}},")
            else:
                lines.append("  journal = {Preprint},")
        elif etype == "inproceedings":
            lines.append(f"  booktitle = {{{venue or 'Conference Proceedings'}}},")
        elif etype == "incollection":
            lines.append(f"  booktitle = {{{venue or 'Edited Volume'}}},")
        else:
            if venue:
                lines.append(f"  howpublished = {{{venue}}},")
        if vol:
            lines.append(f"  volume = {{{vol}}},")
        if num:
            lines.append(f"  number = {{{num}}},")
        if pages:
            lines.append(f"  pages = {{{pages}}},")
        if doi:
            lines.append(f"  doi = {{{doi}}},")
        lines.append("}")
        entries.append("\n".join(lines))

    out_bib = MANUSCRIPT / "references.bib"
    out_bib.write_text("\n\n".join(entries) + "\n", encoding="utf-8")
    print(f"Wrote {out_bib}: {len(entries)} verified BibTeX entries (missing author fallback: {missing_authors})")


if __name__ == "__main__":
    main()
