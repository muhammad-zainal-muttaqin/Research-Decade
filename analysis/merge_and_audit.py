#!/usr/bin/env python3
"""Menggabungkan seluruh hasil coding 4 pekerja swarm + duplikat (1.211 berkas),
melakukan audit konsistensi lintas-shard, dan mencetak diagnostik lengkap.
"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANALYSIS = ROOT / "analysis"
CODED = ANALYSIS / "coded"

FILES = [
    ("shard1_multiview", CODED / "worker_multiview.jsonl"),
    ("shard2_counting", CODED / "worker_counting.jsonl"),
    ("shard3_oilpalm", CODED / "worker_oilpalm.jsonl"),
    ("shard4_reviews", CODED / "worker_reviews.jsonl"),
    ("duplicates", CODED / "duplicates.jsonl"),
]


def main():
    master = {}
    with (ANALYSIS / "pool_master.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            master[r["berkas"]] = r

    merged = {}
    for src_name, path in FILES:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            obj = json.loads(line)
            k = obj["berkas"]
            assert k in master, f"Unknown key {k}"
            assert k not in merged, f"Duplicate key across shards: {k}"
            obj["coded_shard"] = src_name
            merged[k] = obj

    assert len(merged) == len(master) == 1211, f"Count mismatch: {len(merged)} vs {len(master)}"
    print(f"MERGED SUCCESSFULLY: {len(merged)}/1211 records")

    # Audit 1: Corpus roles overall
    roles = Counter(r["corpus_role"] for r in merged.values())
    print("\n=== CORPUS ROLES (N=1,211) ===")
    for k, v in roles.most_common():
        print(f"  {k:32s}: {v:4d} ({100*v/1211:.1f}%)")

    # Audit 2: Exclusion reasons
    excl = Counter(r.get("exclude_reason", "") for r in merged.values() if r["corpus_role"] == "EXCLUDED")
    print("\n=== EXCLUSION REASONS ===")
    for k, v in excl.most_common():
        print(f"  {k:38s}: {v:4d}")

    # Audit 3: Check Data in Brief / dataset papers across shards for consistency
    print("\n=== AUDIT: Data in Brief / dataset papers ===")
    for k, r in sorted(merged.items()):
        m = master[k]
        if "data in brief" in (m["source"] or "").lower() or "data paper" in (m["doc_type"] or "").lower() or "dataset" in (m["title"] or "").lower():
            if r["corpus_role"] in {"EXCLUDED", "P1_COUNTING", "P2_OIL_PALM_FFB_NONCOUNT", "P3_ORCHARD_3D_LOC_NONCOUNT"}:
                if "data in brief" in (m["source"] or "").lower() or "data paper" in (m["doc_type"] or "").lower():
                    print(f"  {k:28s} | {r['coded_shard']:16s} | {r['corpus_role']:26s} | {r.get('exclude_reason',''):15s} | {m['source'][:25]}")

    # Audit 4: Oil palm papers across ALL shards (not just shard 3!)
    print("\n=== AUDIT: Oil palm primary studies across ALL shards ===")
    op_by_shard = Counter()
    op_p1 = []
    for k, r in sorted(merged.items()):
        if r.get("crop") == "oil_palm_ffb" or "oil palm" in (master[k]["title"] or "").lower():
            if r["corpus_role"] in {"P1_COUNTING", "P2_OIL_PALM_FFB_NONCOUNT", "P3_ORCHARD_3D_LOC_NONCOUNT"}:
                op_by_shard[(r["coded_shard"], r["corpus_role"])] += 1
                if r["corpus_role"] == "P1_COUNTING":
                    op_p1.append((k, r["coded_shard"], r["identity_paradigm"], r["class_granularity"], r["view_geometry"], master[k]["year"]))
    for k, v in sorted(op_by_shard.items()):
        print(f"  {k}: {v}")
    print(f"  All oil_palm P1_COUNTING ({len(op_p1)}):")
    for x in op_p1:
        print("   ", x)

    # Audit 5: Multi-view x Multi-class across ALL primary studies
    mv_ids = {"I1_2d_motion_tracking", "I2_2d_appearance_reid_tracking", "I3_3d_geometric_registration", "I4_hybrid_2d3d_or_cross_side"}
    primary = [r for r in merged.values() if r["corpus_role"] in {"P1_COUNTING", "P2_OIL_PALM_FFB_NONCOUNT", "P3_ORCHARD_3D_LOC_NONCOUNT"}]
    p1 = [r for r in merged.values() if r["corpus_role"] == "P1_COUNTING"]
    print(f"\n=== PRIMARY STUDIES: Total={len(primary)}, P1_COUNTING={len(p1)} ===")
    mv_mc_p1 = [r for r in p1 if r["identity_paradigm"] in mv_ids and r["class_granularity"] != "C0_single_class_aggregate"]
    mv_mc_all = [r for r in primary if r["identity_paradigm"] in mv_ids and r["class_granularity"] != "C0_single_class_aggregate"]
    print(f"Multi-view x Multi-class: P1={len(mv_mc_p1)}, All Primary={len(mv_mc_all)}")
    print("  P1 class_consistency_strategy:", dict(Counter(r["class_consistency_strategy"] for r in mv_mc_p1)))
    print("  All Primary class_consistency_strategy:", dict(Counter(r["class_consistency_strategy"] for r in mv_mc_all)))

    # Audit 6: Cross-side reconciliation across ALL primary studies
    cs_p1 = [r for r in p1 if r.get("cross_side_reconciliation") == "yes"]
    cs_all = [r for r in primary if r.get("cross_side_reconciliation") == "yes"]
    print(f"Cross-side reconciliation: P1={len(cs_p1)}, All Primary={len(cs_all)}")
    print("  P1 cross-side x class_granularity:", dict(Counter(r["class_granularity"] for r in cs_p1)))

    # Audit 7: Check any missing year among included primary studies
    no_yr = [k for k, r in merged.items() if r["corpus_role"] in {"P1_COUNTING", "P2_OIL_PALM_FFB_NONCOUNT", "P3_ORCHARD_3D_LOC_NONCOUNT"} and not master[k]["year"]]
    print("\nPrimary studies missing year in pool_master:", no_yr)


if __name__ == "__main__":
    main()
