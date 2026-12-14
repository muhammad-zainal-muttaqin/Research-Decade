# Research Decade

Riset deteksi dan pencacahan (*detection and counting*) berbasis citra, dengan fokus utama tandan buah segar kelapa sawit.

## Isi

| Lokasi | Isi |
|---|---|
| `pool/pdf/` | 1.211 PDF literatur; belum disaring dan belum dinilai |
| `pool/teks/` | Teks hasil ekstraksi setiap PDF, dengan nama berkas yang sama |
| `pool/manifest.csv` | Satu baris per PDF: judul, tahun, DOI, ukuran, jumlah karakter teks, SHA-256 |
| `scopus/QUERY.md` | String kueri verbatim, waktu eksekusi, dan jumlah hasil |
| `scopus/topik/` | Kueri Q1–Q9: `queries.json`, `counts.csv`, respons mentah `raw/`, rekaman `records_*.csv` (gabungan unik: `records_all.csv`), abstrak `enrich.jsonl`, log unduh PDF |
| `scopus/topik/records_tambahan.csv` | Rekaman yang ditemukan di luar kueri Scopus |
| `scopus/topik/pdf_belum_ada.csv` | Rekaman yang PDF-nya belum diperoleh |
| `scopus/metodologi/` | Kueri MA1–MA7 tentang metodologi tinjauan pustaka |
| `scopus/crossref.jsonl`, `scopus/openalex.jsonl` | Cache metadata bibliografis |
| `tools/` | Skrip pencarian, pengayaan, unduh, dan kompresi PDF |

## Perintah

```bash
# Kunci API Elsevier disimpan di luar repo
export ELSEVIER_API_KEY_FILE=/path/ke/kunci.txt
python3 tools/scopus_search.py --queries scopus/topik/queries.json --out scopus/topik
python3 tools/enrich_records.py --records scopus/topik/records_all.csv --cache scopus/topik/enrich.jsonl
python3 tools/fetch_pdfs.py --records <csv: key,doi,title,eid> --enrich scopus/topik/enrich.jsonl --out <folder> --log <log.csv>
python3 tools/kompres_pdf.py --masuk <folder> --keluar pool/pdf --teks pool/teks
```

Ketergantungan Python: `requests`, `PyMuPDF`.
