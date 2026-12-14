#!/usr/bin/env python3
"""Triase awal deterministik atas 1.211 berkas di pool/ untuk menyiapkan paket kerja audit teks penuh oleh swarm.
Tidak menyunting data sumber; keluaran ditulis ke analysis/.
"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANALYSIS = ROOT / "analysis"
TEKS_DIR = ROOT / "pool/teks"

FRUIT_RE = re.compile(
    r"\b(fruit|fruits|orchard|orchards|vineyard|vineyards|tree crop|fresh fruit bunch|ffb|"
    r"oil palm|elaeis guineensis|palm oil|apple|apples|citrus|orange|oranges|mandarin|tangerine|"
    r"mango|mangoes|grape|grapes|grapevine|berry|berries|strawberr|tomato|tomatoes|kiwifruit|kiwi|"
    r"pear|pears|peach|peaches|cherr|blueberr|sweet pepper|bell pepper|capsicum|chili|chilli|"
    r"banana|pineapple|date palm|coconut|pomegranate|avocado|lemon|lime|plum|plums|almond|walnut|"
    r"olive|olives|litchi|lychee|longan|passion fruit|dragon fruit|pitaya|papaya|guava|persimmon|"
    r"apricot|nectarine|fig|figs|melon|watermelon|cucumber|eggplant|aubergine|cocoa|coffee|macadamia|"
    r"hazelnut|pistachio|cranberr|raspberr|blackberr|jujube|loquat|pomelo|grapefruit|mangosteen|"
    r"durian|rambutan|cashew|camellia|waxberry|bayberry|mulberr|kumquat|cacao)\b",
    re.I,
)

OIL_PALM_RE = re.compile(
    r"\b(oil palm|elaeis guineensis|fresh fruit bunch|ffb|palm oil fruit|palm fruit)\b", re.I
)

REVIEW_TITLE_RE = re.compile(
    r"\b(review|survey|state[- ]of[- ]the[- ]art|overview|bibliometric|systematic mapping|scoping study|scoping studies|literature review)\b",
    re.I,
)

NON_AGRI_TITLE_RE = re.compile(
    r"\b(covid|chest x[- ]ray|breast lesion|medical imaging|pedestrian|autonomous driving|nuscenes|kitti|"
    r"indoor scene|salient object|saliency detection|scannet|jacquard|robotic grasp|grasp detection|"
    r"6d pose|6dof pose|safety helmet|steel strip|traffic|vehicle re-?id|person re-?id|crowd counting|"
    r"autonomous navigation|path planning.*machinery|iceberg lettuce|weed detection|plant diseases recognition|"
    r"grain crops|wheat|rice panicle|maize|soybean|cotton)\b",
    re.I,
)

METHODOLOGY_KEYS = {
    "arksey2005scoping", "baumeister1997", "breslin2023miner", "garousi2019mlr",
    "kraus2022", "kunisch2023", "marzi2025bslr", "page2021elaboration",
    "page2021prisma", "sauer2023sixsteps", "tricco2018prismascr", "vanwee2016howto",
    "wohlin2014snowballing", "wohlin2020update",
}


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


def main():
    abs_eid, abs_doi = load_abstracts()
    with (ANALYSIS / "pool_master.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    buckets = Counter()
    triaged = []
    for r in rows:
        key = r["berkas"]
        prov = r["provenance"]
        title = r["title"]
        doc_type = (r["doc_type"] or "").lower()
        qids = {q.strip() for q in (r["qids"] or "").split(";") if q.strip()}
        ma_qids = {q.strip() for q in (r["ma_qids"] or "").split(";") if q.strip()}
        ab = abs_eid.get(r["eid"], "") or abs_doi.get(r["doi"], "")
        if not ab:
            # Grab first 2500 chars of extracted text for triage preview
            txt_p = TEKS_DIR / f"{key}.txt"
            ab = txt_p.read_text(encoding="utf-8", errors="ignore")[:2500]
        title_has_fruit = bool(FRUIT_RE.search(title))
        text_has_fruit = title_has_fruit or bool(FRUIT_RE.search(ab[:2000]))
        is_review = (doc_type == "review") or bool(REVIEW_TITLE_RE.search(title))
        is_oil_palm = bool(OIL_PALM_RE.search(title)) or ("Q3" in qids)

        # Preliminary deterministic triage bucket (all non-duplicate buckets still audited!)
        if prov == "duplicate_in_pool":
            bucket = "EC0_DUPLICATE"
        elif key in METHODOLOGY_KEYS or (ma_qids and ma_qids.issubset({"MA1", "MA2", "MA3", "MA7"}) and not qids):
            bucket = "METHODOLOGY_REVIEW"
        elif is_review and (title_has_fruit or ("Q7" in qids) or ("MA4" in ma_qids) or ("MA6" in ma_qids) or ("Q3" in qids)):
            # Exclude obvious non-fruit agri reviews like weed/disease/grain/navigation
            if NON_AGRI_TITLE_RE.search(title) and not title_has_fruit:
                bucket = "CANDIDATE_EXCLUDED_NON_FRUIT"
            else:
                bucket = "CANDIDATE_REVIEW_AGRI"
        elif is_review and (("Q6" in qids) or ("MA5" in ma_qids) or not title_has_fruit):
            if re.search(r"\b(medical|covid|breast|navigation|weed|disease|grain)\b", title, re.I):
                bucket = "CANDIDATE_EXCLUDED_NON_FRUIT"
            else:
                bucket = "CANDIDATE_REVIEW_CV"
        elif (qids and qids.issubset({"Q8a", "Q8b", "Q8c", "Q8d", "Q8e", "Q9"})) or (
            prov == "supplementary_outside_csv" and not title_has_fruit
        ):
            if re.search(r"\b(medical|covid|breast|helmet|steel|navigation|lettuce|weed|disease|grain)\b", title, re.I):
                bucket = "CANDIDATE_EXCLUDED_NON_FRUIT"
            else:
                bucket = "CANDIDATE_FOUNDATIONAL_CV"
        elif not title_has_fruit and not text_has_fruit:
            bucket = "CANDIDATE_EXCLUDED_NON_FRUIT"
        else:
            # Candidate primary empirical fruit / oil-palm study!
            if is_oil_palm:
                bucket = "CANDIDATE_PRIMARY_OIL_PALM"
            elif qids & {"Q1", "Q4"}:
                bucket = "CANDIDATE_PRIMARY_MULTIVIEW_OR_CLASSWISE"
            elif "Q5" in qids:
                bucket = "CANDIDATE_PRIMARY_RGBD_3D"
            else:
                bucket = "CANDIDATE_PRIMARY_GENERAL_COUNTING"

        buckets[bucket] += 1
        r_out = dict(r)
        r_out["triage_bucket"] = bucket
        r_out["is_oil_palm_flag"] = "1" if is_oil_palm else "0"
        triaged.append(r_out)

    out_csv = ANALYSIS / "pool_triaged.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(triaged[0].keys()))
        w.writeheader()
        w.writerows(triaged)

    print("=== TRIAGE SUMMARY ===")
    for k, v in buckets.most_common():
        print(f"  {k:45s}: {v}")
    print("  TOTAL:", sum(buckets.values()))

    print("\n=== CHECK CANDIDATE_EXCLUDED_NON_FRUIT ===")
    for r in triaged:
        if r["triage_bucket"] == "CANDIDATE_EXCLUDED_NON_FRUIT":
            print(f"  {r['berkas']} ({r['year']}): {r['title'][:95]}")


if __name__ == "__main__":
    main()
