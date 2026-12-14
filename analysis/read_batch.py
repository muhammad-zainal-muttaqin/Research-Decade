#!/usr/bin/env python3
"""Helper membaca batch digest teks penuh untuk pekerja swarm tanpa melampaui konteks."""
import argparse
import json
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", required=True, help="Path to shard JSONL")
    ap.add_argument("--coded", help="Optional path to worker output JSONL to skip already-coded keys")
    ap.add_argument("--start", type=int, default=0, help="Start index in remaining list")
    ap.add_argument("--count", type=int, default=20, help="Number of papers to display")
    ap.add_argument("--max-chars", type=int, default=2600, help="Max chars per digest")
    args = ap.parse_args()

    items = [json.loads(l) for l in Path(args.shard).read_text(encoding="utf-8").splitlines() if l.strip()]
    done = set()
    if args.coded and Path(args.coded).exists():
        for l in Path(args.coded).read_text(encoding="utf-8").splitlines():
            if l.strip():
                try:
                    done.add(json.loads(l).get("berkas", ""))
                except json.JSONDecodeError:
                    pass

    rem = [it for it in items if it["berkas"] not in done]
    print(f"SHARD TOTAL: {len(items)} | CODED: {len(done)} | REMAINING: {len(rem)}")
    batch = rem[args.start:args.start + args.count]
    for idx, it in enumerate(batch, args.start + 1):
        dpath = Path(it["digest_path"])
        txt = dpath.read_text(encoding="utf-8", errors="ignore")
        if len(txt) > args.max_chars:
            txt = txt[:args.max_chars] + "\n...[TRUNCATED; read fulltext_path if needed]..."
        print("=" * 80)
        print(f"[{idx}/{len(rem)}] PRE_HINT={it.get('pre_hint','')}")
        print(txt)
    print("=" * 80)
    print(f"Displayed {len(batch)} items (remaining after this batch if coded: {max(0, len(rem) - len(batch))}).")


if __name__ == "__main__":
    main()
