#!/usr/bin/env python3
"""Memperbaiki triase 1.211 berkas, membagi 1.204 dokumen unik ke dalam 4 shard swarm,
dan mengekstrak ringkasan bukti teks penuh (judul, abstrak, judul bagian, paragraf metode & hasil)
dari pool/teks/<berkas>.txt agar setiap pekerja swarm membaca bukti primer sebenarnya.
"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANALYSIS = ROOT / "analysis"
SHARDS_DIR = ANALYSIS / "shards"
DIGESTS_DIR = SHARDS_DIR / "digests"
TEKS_DIR = ROOT / "pool/teks"

SHARDS_DIR.mkdir(parents=True, exist_ok=True)
DIGESTS_DIR.mkdir(parents=True, exist_ok=True)

# Fixed regex: no trailing \b on stem prefixes like strawberr/blueberr/cherr/cranberr
FRUIT_RE = re.compile(
    r"\b(fruits?|orchards?|vineyards?|tree crops?|fresh fruit bunch\w*|ffb|"
    r"oil palms?|elaeis guineensis|palm oil fruits?|apples?|citrus|oranges?|mandarins?|tangerines?|"
    r"mangoe?s?|grapes?|grapevines?|berr(?:y|ies)|strawberr\w*|tomato(?:es)?|kiwifruits?|kiwis?|"
    r"pears?|peach(?:es)?|cherr(?:y|ies)|blueberr\w*|sweet peppers?|bell peppers?|capsicum|chilli?es?|"
    r"bananas?|pineapples?|date palms?|coconuts?|pomegranates?|avocados?|lemons?|limes?|plums?|"
    r"almonds?|walnuts?|olives?|litchis?|lychees?|longans?|passion fruits?|dragon fruits?|pitayas?|"
    r"papayas?|guavas?|persimmons?|apricots?|nectarines?|figs?|melons?|watermelons?|cucumbers?|"
    r"eggplants?|aubergines?|cocoa|cacao|coffee cherri\w*|macadamias?|hazelnuts?|pistachios?|"
    r"cranberr\w*|raspberr\w*|blackberr\w*|jujubes?|loquats?|pomelos?|grapefruits?|mangosteens?|"
    r"durians?|rambutans?|cashews?|camellia|waxberr\w*|bayberr\w*|mulberr\w*|kumquats?|chestnuts?)\b",
    re.I,
)

OIL_PALM_RE = re.compile(
    r"\b(oil palms?|elaeis guineensis|fresh fruit bunch\w*|palm oil fruits?|palm fruits?)\b", re.I
)

REVIEW_TITLE_RE = re.compile(
    r"\b(review|survey|state[- ]of[- ]the[- ]art|overview|bibliometric|systematic mapping|scoping stud(?:y|ies)|literature review)\b",
    re.I,
)

NON_FRUIT_HARD_RE = re.compile(
    r"\b(covid|chest x[- ]ray|breast lesion|medical imaging|medical object detection|"
    r"safety helmet|steel strips?|autonomous navigation.*machinery|path planning.*machinery|"
    r"iceberg lettuce|weed detection|plant diseases recognition|grain crops)\b",
    re.I,
)

METHODOLOGY_KEYS = {
    "arksey2005scoping", "baumeister1997", "breslin2023miner", "garousi2019mlr",
    "kraus2022", "kunisch2023", "marzi2025bslr", "page2021elaboration",
    "page2021prisma", "sauer2023sixsteps", "tricco2018prismascr", "vanwee2016howto",
    "wohlin2014snowballing", "wohlin2020update",
}

SIGNAL_RE = re.compile(
    r"(multi[- ]?view|multiview|multi[- ]?camera|cross[- ]?view|both sides|two sides|360|encircl|"
    r"double[- ]?count|re[- ]?identif|re-id|track(?:ing|er|ed)|deepsort|bytetrack|botsort|strongsort|"
    r"sort\b|kalman|optical flow|hungarian|sfm|structure[- ]from[- ]motion|slam|nerf|gaussian splat|"
    r"rgb-?d|realsense|kinect|stereo|lidar|point cloud|depth camera|depth map|monocular depth|"
    r"ripeness|maturity|unripe|overripe|under-?ripe|grade|grading|size class|multi-class|class-wise|"
    r"oil palm|elaeis|fresh fruit bunch|\bffb\b|frond|harvest(?:ed)? count|ground truth|"
    r"mota\b|idf1\b|hota\b|idsw|mape\b|rmse\b|mae\b|r2\b|r\^2|map@|f1[- ]score|fps\b|precision|recall)",
    re.I,
)


def load_abstracts():
    abs_by_eid, abs_by_doi = {}, {}
    for sub in ["topik", "metodologi"]:
        p = ROOT / f"scopus/{sub}/enrich.jsonl"
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                obj = json.loads(line)
                ab = (obj.get("abstract") or "").strip()
                if ab:
                    if obj.get("eid"):
                        abs_by_eid[obj["eid"]] = ab
                    if obj.get("doi"):
                        abs_by_doi[obj["doi"].lower()] = ab
    return abs_by_eid, abs_by_doi


def build_digest(key: str, meta: dict, cached_abstract: str) -> str:
    """Create a rich, faithful ~5,000-char excerpt directly from pool/teks/<key>.txt."""
    txt_path = TEKS_DIR / f"{key}.txt"
    raw = txt_path.read_text(encoding="utf-8", errors="ignore")
    # Strip references tail so we don't match keywords in bibliography titles
    ref_m = re.search(r"\n\s*(References|REFERENCES|Bibliography)\s*\n", raw)
    body = raw[:ref_m.start()] if ref_m and ref_m.start() > 2000 else raw

    lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
    # 1. Opening block (title, authors, abstract, intro start)
    opening = body[:2600].strip()

    # 2. Section headings (for structural map)
    headings = []
    for ln in lines:
        if 4 < len(ln) < 110 and re.match(r"^(\d+(\.\d+)*\.?\s+[A-Z]|[IVX]+\.\s+[A-Z]|Abstract|Introduction|Materials|Methods|Methodology|Experiments|Results|Discussion|Conclusion)", ln):
            headings.append(ln)
    headings = headings[:25]

    # 3. High-signal paragraphs from middle + results/conclusion (deduplicated)
    # Chunk body after char 2600 into ~450-char windows on paragraph/line breaks
    tail = body[2600:]
    paras = [p.strip() for p in re.split(r"\n\s*\n", tail) if len(p.strip()) > 60]
    if len(paras) < 8:
        # Fallback: group every 6 lines
        tail_lines = [ln.strip() for ln in tail.splitlines() if ln.strip()]
        paras = [" ".join(tail_lines[i:i + 6]) for i in range(0, len(tail_lines), 6)]

    scored = []
    for idx, p in enumerate(paras):
        hits = len(set(m.group(0).lower() for m in SIGNAL_RE.finditer(p)))
        # Boost results/conclusion/table-caption regions
        bonus = 0
        if re.search(r"\b(Table\s+\d|Result|Conclusion|accuracy|error|R2|MAE|RMSE|MAPE|MOTA|IDF1|mAP|F1|FPS|double[- ]?count|both sides|class|ripeness|maturity)\b", p, re.I):
            bonus += 2
        if hits + bonus >= 2:
            scored.append((hits + bonus, idx, p[:650]))
    scored.sort(key=lambda x: (-x[0], x[1]))
    top_paras = sorted(scored[:7], key=lambda x: x[1])

    # 4. Closing conclusion snippet (last 1000 chars before References)
    closing = body[-1100:].strip() if len(body) > 4000 else ""

    parts = [
        f"KEY: {key} | YEAR: {meta['year']} | QIDS: {meta['qids']} | MA: {meta['ma_qids']} | DOC_TYPE: {meta['doc_type']} | PROV: {meta['provenance']}",
        f"TITLE: {meta['title']}",
        f"SOURCE: {meta['source']} | DOI: {meta['doi']} | CHARS: {meta['karakter_teks']}",
        f"FULLTEXT_PATH: {txt_path}",
    ]
    if cached_abstract:
        parts.append(f"\n--- CACHED ABSTRACT ---\n{cached_abstract[:2000]}")
    parts.append(f"\n--- OPENING FULLTEXT ---\n{opening}")
    if headings:
        parts.append("\n--- SECTION HEADINGS ---\n" + " | ".join(headings))
    if top_paras:
        parts.append("\n--- HIGH-SIGNAL METHOD/RESULT EXCERPTS ---")
        for _, _, p in top_paras:
            parts.append(f"• {re.sub(r'\\s+', ' ', p)}")
    if closing:
        parts.append(f"\n--- CLOSING/CONCLUSION EXCERPT ---\n{closing}")
    return "\n".join(parts)


def main():
    abs_eid, abs_doi = load_abstracts()
    with (ANALYSIS / "pool_master.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    shards = {
        "shard1_multiview_classwise": [],
        "shard2_counting_3d": [],
        "shard3_oilpalm": [],
        "shard4_reviews_cv_method": [],
    }
    duplicates = []
    bucket_counts = Counter()

    for r in rows:
        key = r["berkas"]
        prov = r["provenance"]
        title = r["title"]
        doc_type = (r["doc_type"] or "").lower()
        qids = {q.strip() for q in (r["qids"] or "").split(";") if q.strip()}
        ma_qids = {q.strip() for q in (r["ma_qids"] or "").split(";") if q.strip()}
        ab = abs_eid.get(r["eid"], "") or abs_doi.get(r["doi"], "")

        if prov == "duplicate_in_pool":
            duplicates.append(r)
            bucket_counts["EC0_DUPLICATE"] += 1
            continue

        # Write digest for every unique document
        digest_text = build_digest(key, r, ab)
        digest_path = DIGESTS_DIR / f"{key}.txt"
        digest_path.write_text(digest_text, encoding="utf-8")

        title_has_fruit = bool(FRUIT_RE.search(title))
        ab_preview = ab[:2000] if ab else digest_text[:3000]
        text_has_fruit = title_has_fruit or bool(FRUIT_RE.search(ab_preview))
        is_review = (doc_type == "review") or bool(REVIEW_TITLE_RE.search(title))
        is_oil_palm = bool(OIL_PALM_RE.search(title)) or ("Q3" in qids)

        entry = dict(r)
        entry["digest_path"] = str(digest_path)
        entry["fulltext_path"] = str(TEKS_DIR / f"{key}.txt")

        if key in METHODOLOGY_KEYS or (ma_qids and ma_qids.issubset({"MA1", "MA2", "MA3", "MA7"}) and not qids):
            entry["pre_hint"] = "METHODOLOGY_REVIEW"
            shards["shard4_reviews_cv_method"].append(entry)
        elif NON_FRUIT_HARD_RE.search(title):
            entry["pre_hint"] = "LIKELY_EXCLUDED_EC1"
            shards["shard4_reviews_cv_method"].append(entry)
        elif is_review:
            entry["pre_hint"] = "CANDIDATE_REVIEW_AGRI" if (title_has_fruit or (qids & {"Q3", "Q7"}) or (ma_qids & {"MA4", "MA6"})) else "CANDIDATE_REVIEW_CV"
            shards["shard4_reviews_cv_method"].append(entry)
        elif (qids and qids.issubset({"Q8a", "Q8b", "Q8c", "Q8d", "Q8e", "Q9"})) or (
            prov == "supplementary_outside_csv" and not title_has_fruit
        ):
            entry["pre_hint"] = "CANDIDATE_FOUNDATIONAL_CV"
            shards["shard4_reviews_cv_method"].append(entry)
        elif is_oil_palm:
            entry["pre_hint"] = "CANDIDATE_OIL_PALM"
            shards["shard3_oilpalm"].append(entry)
        elif (qids & {"Q1", "Q4"}) or re.search(r"(track|multi[- ]?view|double[- ]?count|both sides|slam|sfm|re-?id|ripeness|maturity|class-wise|multi-class)", title, re.I):
            entry["pre_hint"] = "CANDIDATE_MULTIVIEW_OR_CLASSWISE"
            shards["shard1_multiview_classwise"].append(entry)
        else:
            entry["pre_hint"] = "CANDIDATE_COUNTING_OR_3D"
            shards["shard2_counting_3d"].append(entry)

        bucket_counts[entry["pre_hint"]] += 1

    # Write shards as JSONL
    for sname, items in shards.items():
        p = SHARDS_DIR / f"{sname}.jsonl"
        with p.open("w", encoding="utf-8") as f:
            for it in items:
                f.write(json.dumps(it, ensure_ascii=False) + "\n")
        print(f"Wrote {p.name}: {len(items)} items")

    # Write deterministic duplicates record
    dup_out = ANALYSIS / "coded"
    dup_out.mkdir(exist_ok=True)
    with (dup_out / "duplicates.jsonl").open("w", encoding="utf-8") as f:
        for d in duplicates:
            rec = {
                "berkas": d["berkas"],
                "corpus_role": "EXCLUDED",
                "exclude_reason": "EC0_duplicate",
                "evidence_quote": f"Exact duplicate DOI ({d['doi']}) of retained pool record '{d['duplicate_of']}'.",
            }
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"Wrote duplicates.jsonl: {len(duplicates)} items")
    print("\nPre-hint breakdown:", dict(bucket_counts))
    print("Total unique assigned to 4 shards:", sum(len(v) for v in shards.values()))
    print("Total accounted (shards + duplicates):", sum(len(v) for v in shards.values()) + len(duplicates))


if __name__ == "__main__":
    main()
