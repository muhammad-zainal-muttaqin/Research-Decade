#!/usr/bin/env python3
"""Membangun tabel induk metadata untuk 1.211 berkas di pool/ tanpa menyunting data sumber."""
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "analysis"
OUT_DIR.mkdir(exist_ok=True)


def norm_title(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def load_scopus_topik():
    by_doi, by_title = {}, {}
    with (ROOT / "scopus/topik/records_all.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = (r.get("doi") or "").strip().lower()
            if d:
                by_doi[d] = r
            nt = norm_title(r.get("title", ""))
            if nt:
                by_title[nt] = r
    return by_doi, by_title


def load_tambahan():
    by_doi, by_key = {}, {}
    with (ROOT / "scopus/topik/records_tambahan.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = (r.get("doi") or "").strip().lower()
            if d:
                by_doi[d] = r
            if r.get("key"):
                by_key[r["key"].strip()] = r
    return by_doi, by_key


def load_ma():
    by_doi, by_title = defaultdict(list), defaultdict(list)
    for p in sorted((ROOT / "scopus/metodologi").glob("records_MA*.csv")):
        with p.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                d = (r.get("doi") or "").strip().lower()
                if d:
                    by_doi[d].append(r["qid"])
                nt = norm_title(r.get("title", ""))
                if nt:
                    by_title[nt].append(r["qid"])
    return by_doi, by_title


def load_crossref():
    by_doi = {}
    p = ROOT / "scopus/crossref.jsonl"
    if p.exists():
        with p.open(encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                obj = json.loads(line)
                d = (obj.get("doi") or "").strip().lower()
                if d:
                    by_doi[d] = obj.get("msg") or {}
    return by_doi


def load_openalex():
    by_key, by_doi = {}, {}
    p = ROOT / "scopus/openalex.jsonl"
    if p.exists():
        with p.open(encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                obj = json.loads(line)
                w = obj.get("work") or {}
                k = (obj.get("key") or "").strip()
                if k:
                    by_key[k] = w
                d = (w.get("doi") or "").replace("https://doi.org/", "").strip().lower()
                if d:
                    by_doi[d] = w
    return by_key, by_doi


def load_enrich():
    by_eid, by_doi = {}, {}
    for sub in ["topik", "metodologi"]:
        p = ROOT / f"scopus/{sub}/enrich.jsonl"
        if p.exists():
            with p.open(encoding="utf-8") as f:
                for line in f:
                    if not line.strip():
                        continue
                    obj = json.loads(line)
                    if obj.get("eid"):
                        by_eid[obj["eid"]] = obj
                    d = (obj.get("doi") or "").strip().lower()
                    if d and d not in by_doi:
                        by_doi[d] = obj
    return by_eid, by_doi


def extract_cr_year(msg):
    for k in ("published-print", "published-online", "issued", "created"):
        parts = (msg.get(k) or {}).get("date-parts") or []
        if parts and parts[0] and parts[0][0]:
            return str(parts[0][0])
    return ""


def extract_cr_authors(msg):
    out = []
    for a in msg.get("author") or []:
        fam = (a.get("family") or "").strip()
        giv = (a.get("given") or "").strip()
        if fam and giv:
            out.append(f"{fam}, {giv}")
        elif fam:
            out.append(fam)
        elif a.get("name"):
            out.append(a["name"].strip())
    return "; ".join(out)


def clean_year(y: str) -> str:
    m = re.search(r"(19\d{2}|20\d{2})", str(y or ""))
    return m.group(1) if m else ""


def main():
    topik_doi, topik_title = load_scopus_topik()
    tamb_doi, tamb_key = load_tambahan()
    ma_doi, ma_title = load_ma()
    cr_doi = load_crossref()
    oa_key, oa_doi = load_openalex()
    enr_eid, enr_doi = load_enrich()

    with (ROOT / "pool/manifest.csv").open(encoding="utf-8") as f:
        manifest = list(csv.DictReader(f))

    # Identify duplicate DOIs inside manifest (prefer standard authorYYYYword key over long slug / duplicate)
    doi_groups = defaultdict(list)
    for r in manifest:
        d = (r["doi"] or "").strip().lower()
        if d:
            doi_groups[d].append(r)

    dup_drop = {}
    for d, items in doi_groups.items():
        if len(items) > 1:
            # Rank: prefer shorter author-year key, with year populated, without "(duplicate" in title
            def score(x):
                has_dup_word = "duplicate" in x["judul"].lower()
                has_hyphen_slug = x["berkas"].count("-") >= 3
                has_year = bool(clean_year(x["tahun"]))
                in_scopus_key = bool(re.match(r"^[a-z]+\d{4}[a-z0-9]+$", x["berkas"]))
                return (
                    int(not has_dup_word),
                    int(not has_hyphen_slug),
                    int(in_scopus_key),
                    int(has_year),
                    int(x["karakter_teks"] or 0),
                )
            ranked = sorted(items, key=score, reverse=True)
            keep = ranked[0]["berkas"]
            for loser in ranked[1:]:
                dup_drop[loser["berkas"]] = keep

    rows = []
    provenance_counts = Counter()
    for r in manifest:
        key = r["berkas"]
        doi = (r["doi"] or "").strip().lower()
        nt = norm_title(r["judul"])
        sc = topik_doi.get(doi) or topik_title.get(nt)
        tb = tamb_doi.get(doi) or tamb_key.get(key)
        ma_qids = sorted(set(ma_doi.get(doi, []) + ma_title.get(nt, [])))
        cr = cr_doi.get(doi, {})
        oa = oa_key.get(key) or oa_doi.get(doi) or {}
        enr = (enr_eid.get(sc["eid"]) if sc else None) or enr_doi.get(doi) or {}

        # Provenance bucket
        if key in dup_drop:
            prov = "duplicate_in_pool"
        elif sc and ma_qids:
            prov = "scopus_topik_and_ma"
        elif sc:
            prov = "scopus_topik"
        elif tb:
            prov = "tambahan"
        elif ma_qids:
            prov = "scopus_ma_only"
        else:
            prov = "supplementary_outside_csv"
        provenance_counts[prov] += 1

        # Best year
        year = (
            clean_year(sc["year"] if sc else "")
            or clean_year(tb["year"] if tb else "")
            or clean_year(r["tahun"])
            or extract_cr_year(cr)
            or str(oa.get("publication_year") or "")
        )

        # Best title
        title = (
            (sc["title"] if sc else "")
            or (tb["title"] if tb else "")
            or ((cr.get("title") or [""])[0] if cr else "")
            or r["judul"]
        ).strip()

        # Best venue/source
        source = (
            (sc["source"] if sc else "")
            or (tb["source"] if tb else "")
            or ((cr.get("container-title") or [""])[0] if cr else "")
            or (((oa.get("primary_location") or {}).get("source") or {}).get("display_name") or "")
        ).strip()

        # Authors
        authors = extract_cr_authors(cr)
        if not authors and oa.get("authorships"):
            authors = "; ".join(
                (a.get("author") or {}).get("display_name", "")
                for a in oa["authorships"]
                if (a.get("author") or {}).get("display_name")
            )
        first_author = (sc["first_author"] if sc else "") or (tb["first_author"] if tb else "")
        if not first_author and authors:
            first_author = authors.split(";")[0].strip()

        doc_type = (sc["doc_type"] if sc else "") or (tb["doc_type"] if tb else "") or (cr.get("type") or "")
        source_type = (sc["source_type"] if sc else "") or (tb["source_type"] if tb else "")
        qids = (sc["qids"] if sc else "") or (tb["idx"] if tb else "")
        cited_by = (sc["cited_by"] if sc else "") or (tb["cited_by"] if tb else "") or str(cr.get("is-referenced-by-count") or "")
        affil_country = (sc["affil_country"] if sc else "") or (tb["affil_country"] if tb else "")
        abstract = (enr.get("abstract") or "").strip()

        rows.append({
            "berkas": key,
            "provenance": prov,
            "duplicate_of": dup_drop.get(key, ""),
            "eid": sc["eid"] if sc else (tb["eid"] if tb else ""),
            "doi": doi,
            "qids": qids,
            "ma_qids": ";".join(ma_qids),
            "year": year,
            "first_author": first_author,
            "authors": authors,
            "title": title,
            "source": source,
            "source_type": source_type,
            "doc_type": doc_type,
            "volume": (sc["volume"] if sc else "") or (tb["volume"] if tb else "") or (cr.get("volume") or ""),
            "issue": (sc["issue"] if sc else "") or (tb["issue"] if tb else "") or (cr.get("issue") or ""),
            "pages": (sc["pages"] if sc else "") or (tb["pages"] if tb else "") or (cr.get("page") or ""),
            "article_number": (sc["article_number"] if sc else "") or (tb["article_number"] if tb else "") or (cr.get("article-number") or ""),
            "cited_by": cited_by,
            "affil_country": affil_country,
            "karakter_teks": r["karakter_teks"],
            "has_abstract_cache": "1" if abstract else "0",
        })

    fields = list(rows[0].keys())
    out_csv = OUT_DIR / "pool_master.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    print("Wrote:", out_csv, f"({len(rows)} rows)")
    print("Provenance counts:", dict(provenance_counts))
    print("Duplicates marked to drop:", dup_drop)
    print("Year filled after enrichment:", sum(1 for x in rows if x["year"]), "/", len(rows))
    print("Source filled:", sum(1 for x in rows if x["source"]), "/", len(rows))
    print("Authors filled:", sum(1 for x in rows if x["authors"]), "/", len(rows))


if __name__ == "__main__":
    main()
