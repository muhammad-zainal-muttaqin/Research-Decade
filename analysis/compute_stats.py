#!/usr/bin/env python3
"""Harmonisasi korpus 1.211 makalah dan komputasi statistik otoritatif untuk naskah COMPAG.
Menghasilkan:
  - analysis/master_coded_1211.jsonl
  - analysis/master_coded_1211.csv
  - analysis/stats_summary.json
Seluruh angka pada naskah, tabel, dan gambar wajib bersumber dari berkas ini.
"""
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANALYSIS = ROOT / "analysis"
CODED = ANALYSIS / "coded"

# 15 peer-reviewed benchmark dataset descriptor papers harmonized consistently across all crops
BENCHMARK_DATASET_KEYS = {
    "arizasentis2023dataset",
    "arizasentis2024grapemots",
    "barbole2023grapesnet",
    "genemola2019kfuji",
    "genemola2020fuji",
    "genemola2020lfuji",
    "genemola2021pfuji",
    "genemola2024amodalapplesize",
    "goh2025outdoor",
    "indriani2026sawitmvc",
    "omar2024outdoor",
    "restrepoarias2023ripsetcocoacnch12",
    "sanya2024coffee",
    "suharjito2023annotated",
    "suharjito2025oil",
}

YEAR_OVERRIDES = {
    "li2025precision": "2025",
    "autonomousnavigation": "2026",
    "a-systematic-review-of-yolo-based-object-detection-in-medical-imaging-advances-c": "2025",
    "yolov5s-bc-an-improved-yolov5s-based-method-for-real-time-apple-detection": "2023",
}

MV_PARADIGMS = {
    "I1_2d_motion_tracking",
    "I2_2d_appearance_reid_tracking",
    "I3_3d_geometric_registration",
    "I4_hybrid_2d3d_or_cross_side",
}


def load_scopus_counts():
    out = {}
    for sub in ["topik", "metodologi"]:
        rows = []
        with (ROOT / f"scopus/{sub}/counts.csv").open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                rows.append({
                    "qid": r["qid"],
                    "executed_utc": r["executed_utc"],
                    "total_results": int(r["total_results"]),
                    "retrieved": int(r["retrieved"]),
                })
        out[sub] = {
            "queries": rows,
            "sum_total_results": sum(x["total_results"] for x in rows),
            "sum_retrieved": sum(x["retrieved"] for x in rows),
        }
    with (ROOT / "scopus/topik/records_all.csv").open(encoding="utf-8") as f:
        out["topik"]["unique_records"] = sum(1 for _ in csv.DictReader(f))
    with (ROOT / "scopus/topik/records_tambahan.csv").open(encoding="utf-8") as f:
        out["topik"]["tambahan_records"] = sum(1 for _ in csv.DictReader(f))
    with (ROOT / "scopus/topik/pdf_belum_ada.csv").open(encoding="utf-8") as f:
        out["topik"]["unretrieved_reports"] = sum(1 for _ in csv.DictReader(f))
    ma_eids = set()
    for p in sorted((ROOT / "scopus/metodologi").glob("records_MA*.csv")):
        with p.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ma_eids.add(r["eid"])
    out["metodologi"]["unique_eids"] = len(ma_eids)
    return out


def split_ec3(rec):
    """Distinguish non-English full text vs conceptual/no-empirical-eval within EC3."""
    if rec.get("exclude_reason") != "EC3_no_empirical_eval_or_non_english":
        return rec.get("exclude_reason", "")
    eq = (rec.get("evidence_quote") or "").lower()
    if any(w in eq for w in [
        "chinese", "mandarin", "non-english", "thai", "spanish", "portuguese",
        "korean", "japanese", "indonesian", "turkish", "russian", "german", "french"
    ]):
        return "EC3_non_english"
    return "EC4_no_empirical_eval"


def main():
    master = {}
    with (ANALYSIS / "pool_master.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            master[r["berkas"]] = r

    coded = {}
    for src_name, path in [
        ("shard1_multiview", CODED / "worker_multiview.jsonl"),
        ("shard2_counting", CODED / "worker_counting.jsonl"),
        ("shard3_oilpalm", CODED / "worker_oilpalm.jsonl"),
        ("shard4_reviews", CODED / "worker_reviews.jsonl"),
        ("duplicates", CODED / "duplicates.jsonl"),
    ]:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            o = json.loads(line)
            o["coded_shard"] = src_name
            coded[o["berkas"]] = o

    assert len(coded) == len(master) == 1211

    records = []
    for k in sorted(master):
        m = dict(master[k])
        c = dict(coded[k])
        year = m["year"] or YEAR_OVERRIDES.get(k, "")
        m["year"] = year

        # Harmonize the 15 peer-reviewed dataset descriptor papers into BENCHMARK_DATASET
        if k in BENCHMARK_DATASET_KEYS:
            c["original_role_before_harmonization"] = c["corpus_role"]
            c["corpus_role"] = "BENCHMARK_DATASET"
            c["exclude_reason"] = ""
            c["exclude_reason_fine"] = ""
        else:
            c["original_role_before_harmonization"] = c["corpus_role"]
            c["exclude_reason_fine"] = split_ec3(c) if c["corpus_role"] == "EXCLUDED" else ""

        merged = {**m, **c}
        records.append(merged)

    # Save harmonized JSONL & CSV
    out_jsonl = ANALYSIS / "master_coded_1211.jsonl"
    with out_jsonl.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    all_keys = list(dict.fromkeys(k for r in records for k in r.keys()))
    out_csv = ANALYSIS / "master_coded_1211.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=all_keys)
        w.writeheader()
        w.writerows(records)

    # Compute comprehensive statistics
    scopus = load_scopus_counts()
    roles = Counter(r["corpus_role"] for r in records)
    excl_fine = Counter(r["exclude_reason_fine"] for r in records if r["corpus_role"] == "EXCLUDED")
    prov_counts = Counter(r["provenance"] for r in records)

    p1 = [r for r in records if r["corpus_role"] == "P1_COUNTING"]
    p2 = [r for r in records if r["corpus_role"] == "P2_OIL_PALM_FFB_NONCOUNT"]
    p3 = [r for r in records if r["corpus_role"] == "P3_ORCHARD_3D_LOC_NONCOUNT"]
    primary_all = p1 + p2 + p3
    benchmarks = [r for r in records if r["corpus_role"] == "BENCHMARK_DATASET"]
    rev_agri = [r for r in records if r["corpus_role"] == "SECONDARY_REVIEW_AGRI"]
    rev_cv = [r for r in records if r["corpus_role"] == "SECONDARY_REVIEW_CV"]
    cv_transfer = [r for r in records if r["corpus_role"] == "FOUNDATIONAL_CV_TRANSFER"]
    method_rev = [r for r in records if r["corpus_role"] == "METHODOLOGY_REVIEW"]

    # Helper cross-tab
    def crosstab(items, row_key, col_key):
        tbl = defaultdict(Counter)
        for r in items:
            tbl[str(r.get(row_key, ""))][str(r.get(col_key, ""))] += 1
        return {rk: dict(cv) for rk, cv in sorted(tbl.items())}

    # Multi-view x Multi-class in P1 and Primary All
    p1_mv = [r for r in p1 if r["identity_paradigm"] in MV_PARADIGMS]
    p1_mc = [r for r in p1 if r["class_granularity"] != "C0_single_class_aggregate"]
    p1_mv_mc = [r for r in p1 if r["identity_paradigm"] in MV_PARADIGMS and r["class_granularity"] != "C0_single_class_aggregate"]
    p1_cs = [r for r in p1 if r.get("cross_side_reconciliation") == "yes"]
    p1_cs_mc = [r for r in p1_cs if r["class_granularity"] != "C0_single_class_aggregate"]

    # Oil palm primary cohort (P1 oil palm + P2 oil palm)
    oil_palm_p1 = [r for r in p1 if r.get("crop") == "oil_palm_ffb"]
    oil_palm_p2 = [r for r in p2]  # all 157 P2 are oil palm FFB studies (incl 1 multi_crop oil palm FFB)
    oil_palm_primary = oil_palm_p1 + oil_palm_p2
    non_palm_p1 = [r for r in p1 if r.get("crop") != "oil_palm_ffb"]

    # Oil palm benchmark datasets
    oil_palm_benchmarks = [r for r in benchmarks if r.get("crop") == "oil_palm_ffb" or "oil palm" in r["title"].lower() or "sawit" in r["berkas"].lower()]

    # Temporal trends (2012-2026+)
    years_p1_by_id = crosstab(p1, "year", "identity_paradigm")
    years_all_primary_by_role = crosstab(primary_all, "year", "corpus_role")
    years_p1_by_class = crosstab(p1, "year", "class_granularity")

    # Top journals in P1 & Primary All
    venues_p1 = Counter(r["source"] for r in p1 if r["source"]).most_common(15)
    venues_primary = Counter(r["source"] for r in primary_all if r["source"]).most_common(15)

    # Countries (split by "; ")
    country_p1 = Counter()
    for r in p1:
        for c in (r.get("affil_country") or "").split(";"):
            c = c.strip()
            if c:
                country_p1[c] += 1

    # Extract clean numeric KPI stats (MAPE/relative error & R2) from P1 for Fig. 6b
    kpi_points = []
    for r in p1:
        kc = r.get("kpi_counting") or ""
        kd = r.get("kpi_detection") or ""
        kt = r.get("kpi_tracking") or ""
        # Extract R2
        r2_vals = [float(x) for x in re.findall(r"R\^?2\s*[=≈]\s*(0?\.\d+|1\.0+)", kc, re.I)]
        r2_vals = [v for v in r2_vals if 0.0 < v <= 1.0]
        # Extract MAPE / relative error / WMAPE / NRMSE / MAE%
        mape_vals = [
            float(x)
            for x in re.findall(r"(?:MAPE|WMAPE|MAEP|rel(?:ative)?\s*error|count(?:ing)?\s*error|error(?:\s*rate)?)\s*[=≈<]\s*(\d+(?:\.\d+)?)\s*%", kc, re.I)
        ]
        mape_vals = [v for v in mape_vals if 0.0 <= v <= 60.0]
        # Extract mAP@0.5
        map50_vals = []
        for m in re.finditer(r"mAP(?:@?0?\.?50?)?\s*[=≈]\s*(\d+(?:\.\d+)?)\s*(%?)", kd, re.I):
            val = float(m.group(1))
            if val <= 1.0 and not m.group(2):
                val *= 100.0
            if 20.0 <= val <= 100.0:
                map50_vals.append(val)
        if r2_vals or mape_vals or map50_vals:
            kpi_points.append({
                "berkas": r["berkas"],
                "year": r["year"],
                "crop": r["crop"],
                "identity_paradigm": r["identity_paradigm"],
                "class_granularity": r["class_granularity"],
                "ground_truth_type": r["ground_truth_type"],
                "r2_best": max(r2_vals) if r2_vals else None,
                "mape_best": min(mape_vals) if mape_vals else None,
                "map50_best": max(map50_vals) if map50_vals else None,
                "kpi_counting_raw": kc,
                "kpi_detection_raw": kd,
                "kpi_tracking_raw": kt,
            })

    # Prior agricultural review audit stats
    rev_agri_stats = {
        "total": len(rev_agri),
        "review_type": dict(Counter(r.get("review_type", "") for r in rev_agri)),
        "covers_cross_view_identity": dict(Counter(r.get("covers_cross_view_identity", "") for r in rev_agri)),
        "covers_class_wise_inventory": dict(Counter(r.get("covers_class_wise_inventory", "") for r in rev_agri)),
        "covers_oil_palm_ffb": dict(Counter(r.get("covers_oil_palm_ffb", "") for r in rev_agri)),
    }

    summary = {
        "scopus": scopus,
        "pool_total": len(records),
        "pool_unique": len(records) - excl_fine["EC0_duplicate"],
        "provenance_counts": dict(prov_counts),
        "corpus_roles": dict(roles),
        "exclusion_reasons": dict(excl_fine),
        "primary_counts": {
            "total_primary_empirical": len(primary_all),
            "P1_COUNTING": len(p1),
            "P2_OIL_PALM_FFB_NONCOUNT": len(p2),
            "P3_ORCHARD_3D_LOC_NONCOUNT": len(p3),
            "BENCHMARK_DATASET": len(benchmarks),
        },
        "P1_distributions": {
            "year": dict(sorted(Counter(r["year"] for r in p1).items())),
            "crop": dict(Counter(r["crop"] for r in p1).most_common()),
            "canopy_geometry": dict(Counter(r["canopy_geometry"] for r in p1).most_common()),
            "environment": dict(Counter(r["environment"] for r in p1).most_common()),
            "platform": dict(Counter(r["platform"] for r in p1).most_common()),
            "sensor_modality": dict(Counter(r["sensor_modality"] for r in p1).most_common()),
            "view_geometry": dict(Counter(r["view_geometry"] for r in p1).most_common()),
            "identity_paradigm": dict(Counter(r["identity_paradigm"] for r in p1).most_common()),
            "cross_side_reconciliation": dict(Counter(r["cross_side_reconciliation"] for r in p1)),
            "class_granularity": dict(Counter(r["class_granularity"] for r in p1).most_common()),
            "class_consistency_strategy_all_p1": dict(Counter(r["class_consistency_strategy"] for r in p1)),
            "detector_family": dict(Counter(r["detector_family"] for r in p1).most_common()),
            "validation_setting": dict(Counter(r["validation_setting"] for r in p1).most_common()),
            "ground_truth_type": dict(Counter(r["ground_truth_type"] for r in p1).most_common()),
            "dataset_public": dict(Counter(r["dataset_public"] for r in p1)),
            "doc_type": dict(Counter(r["doc_type"] for r in p1).most_common()),
            "top_venues": venues_p1,
            "top_countries": country_p1.most_common(15),
        },
        "P1_multiview_and_classwise": {
            "n_multiview_I1_I4": len(p1_mv),
            "pct_multiview_I1_I4": round(100 * len(p1_mv) / len(p1), 1),
            "n_multiclass_C1_C4": len(p1_mc),
            "pct_multiclass_C1_C4": round(100 * len(p1_mc) / len(p1), 1),
            "n_mv_and_mc": len(p1_mv_mc),
            "pct_mv_and_mc_of_p1": round(100 * len(p1_mv_mc) / len(p1), 1),
            "mv_mc_consistency_strategy": dict(Counter(r["class_consistency_strategy"] for r in p1_mv_mc)),
            "n_cross_side": len(p1_cs),
            "pct_cross_side_of_p1": round(100 * len(p1_cs) / len(p1), 1),
            "cross_side_by_identity": dict(Counter(r["identity_paradigm"] for r in p1_cs)),
            "cross_side_by_class": dict(Counter(r["class_granularity"] for r in p1_cs)),
            "n_cross_side_and_mc": len(p1_cs_mc),
            "cross_side_mc_keys": [r["berkas"] for r in p1_cs_mc],
            "mv_mc_explicit_keys": {
                strat: sorted(r["berkas"] for r in p1_mv_mc if r["class_consistency_strategy"] == strat)
                for strat in sorted({r["class_consistency_strategy"] for r in p1_mv_mc})
            },
        },
        "P1_crosstabs": {
            "identity_x_class": crosstab(p1, "identity_paradigm", "class_granularity"),
            "identity_x_canopy": crosstab(p1, "identity_paradigm", "canopy_geometry"),
            "identity_x_view": crosstab(p1, "identity_paradigm", "view_geometry"),
            "identity_x_sensor": crosstab(p1, "identity_paradigm", "sensor_modality"),
            "identity_x_gt": crosstab(p1, "identity_paradigm", "ground_truth_type"),
            "sensor_x_canopy": crosstab(p1, "sensor_modality", "canopy_geometry"),
            "crop_x_identity": crosstab(p1, "crop", "identity_paradigm"),
            "crop_x_class": crosstab(p1, "crop", "class_granularity"),
            "year_x_identity": years_p1_by_id,
            "year_x_class": years_p1_by_class,
        },
        "primary_all_crosstabs": {
            "year_x_role": years_all_primary_by_role,
            "crop_x_role": crosstab(primary_all, "crop", "corpus_role"),
            "sensor_x_canopy_p1_p3": crosstab(p1 + p3, "sensor_modality", "canopy_geometry"),
            "top_venues_primary": venues_primary,
        },
        "P3_distributions": {
            "total": len(p3),
            "crop": dict(Counter(r["crop"] for r in p3).most_common()),
            "sensor_modality": dict(Counter(r["sensor_modality"] for r in p3).most_common()),
            "identity_paradigm": dict(Counter(r["identity_paradigm"] for r in p3).most_common()),
            "canopy_geometry": dict(Counter(r["canopy_geometry"] for r in p3).most_common()),
            "ground_truth_type": dict(Counter(r["ground_truth_type"] for r in p3).most_common()),
        },
        "oil_palm_stress_test": {
            "total_oil_palm_primary": len(oil_palm_primary),
            "oil_palm_P1_counting": len(oil_palm_p1),
            "oil_palm_P2_noncount": len(oil_palm_p2),
            "oil_palm_benchmark_datasets": len(oil_palm_benchmarks),
            "oil_palm_P1_keys": [r["berkas"] for r in oil_palm_p1],
            "oil_palm_benchmark_keys": [r["berkas"] for r in oil_palm_benchmarks],
            "environment": dict(Counter(r["environment"] for r in oil_palm_primary)),
            "canopy_geometry": dict(Counter(r["canopy_geometry"] for r in oil_palm_primary)),
            "sensor_modality": dict(Counter(r["sensor_modality"] for r in oil_palm_primary)),
            "view_geometry": dict(Counter(r["view_geometry"] for r in oil_palm_primary)),
            "identity_paradigm": dict(Counter(r["identity_paradigm"] for r in oil_palm_primary)),
            "class_granularity": dict(Counter(r["class_granularity"] for r in oil_palm_primary)),
            "num_fruit_classes": dict(sorted(Counter(int(r.get("num_fruit_classes") or 0) for r in oil_palm_primary).items())),
            "dataset_public": dict(Counter(r["dataset_public"] for r in oil_palm_primary)),
            "non_palm_P1_total": len(non_palm_p1),
            "non_palm_P1_multiview_pct": round(100 * sum(1 for r in non_palm_p1 if r["identity_paradigm"] in MV_PARADIGMS) / len(non_palm_p1), 1),
            "non_palm_P1_cross_side_pct": round(100 * sum(1 for r in non_palm_p1 if r.get("cross_side_reconciliation") == "yes") / len(non_palm_p1), 1),
            "non_palm_P1_multiclass_pct": round(100 * sum(1 for r in non_palm_p1 if r["class_granularity"] != "C0_single_class_aggregate") / len(non_palm_p1), 1),
        },
        "prior_reviews_agri": rev_agri_stats,
        "cv_transfer_and_surveys": {
            "foundational_cv_total": len(cv_transfer),
            "foundational_cv_by_layer": dict(Counter(r.get("cv_transfer_layer", "") for r in cv_transfer)),
            "secondary_review_cv_total": len(rev_cv),
            "methodology_review_total": len(method_rev),
        },
        "benchmark_datasets": [
            {
                "berkas": r["berkas"],
                "year": r["year"],
                "first_author": r["first_author"],
                "source": r["source"],
                "title": r["title"],
                "doi": r["doi"],
                "evidence_quote": r.get("evidence_quote", ""),
            }
            for r in benchmarks
        ],
        "kpi_points_count": len(kpi_points),
        "kpi_points": kpi_points,
    }

    out_json = ANALYSIS / "stats_summary.json"
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {out_jsonl}, {out_csv}, and {out_json}")
    print("\n=== AUTHORITATIVE HEADLINE NUMBERS ===")
    print("Pool total:", summary["pool_total"], "| Unique:", summary["pool_unique"])
    print("Roles:", summary["corpus_roles"])
    print("Exclusions:", summary["exclusion_reasons"])
    print("Primary empirical:", summary["primary_counts"])
    print("P1 Identity:", summary["P1_distributions"]["identity_paradigm"])
    print("P1 Class:", summary["P1_distributions"]["class_granularity"])
    print("P1 MV x MC:", summary["P1_multiview_and_classwise"]["n_mv_and_mc"], summary["P1_multiview_and_classwise"]["mv_mc_consistency_strategy"])
    print("P1 Cross-side:", summary["P1_multiview_and_classwise"]["n_cross_side"], "| Cross-side & MC:", summary["P1_multiview_and_classwise"]["n_cross_side_and_mc"])
    print("P1 GT:", summary["P1_distributions"]["ground_truth_type"])
    print("P1 Validation:", summary["P1_distributions"]["validation_setting"])
    print("P1 Public dataset:", summary["P1_distributions"]["dataset_public"])
    print("Oil Palm Primary:", summary["oil_palm_stress_test"]["total_oil_palm_primary"],
          "| P1:", summary["oil_palm_stress_test"]["oil_palm_P1_counting"],
          "| P2:", summary["oil_palm_stress_test"]["oil_palm_P2_noncount"],
          "| Benchmarks:", summary["oil_palm_stress_test"]["oil_palm_benchmark_datasets"])
    print("Oil Palm Identity:", summary["oil_palm_stress_test"]["identity_paradigm"])
    print("Oil Palm Env:", summary["oil_palm_stress_test"]["environment"])
    print("Oil Palm Canopy:", summary["oil_palm_stress_test"]["canopy_geometry"])
    print("Prior Agri Reviews:", summary["prior_reviews_agri"])
    print("Extracted KPI points:", summary["kpi_points_count"])


if __name__ == "__main__":
    main()
