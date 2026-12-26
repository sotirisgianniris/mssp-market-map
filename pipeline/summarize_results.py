#!/usr/bin/env python3
"""Summarize a classified company list: gate pass rate, tiers, core services, committee roles.

Works on the canonical CSV produced by rubric/classification/normalize_output.py, or on a
JSONL of classification objects.

Usage:
  python3 pipeline/summarize_results.py output/clay-export-sample.normalized.csv
  python3 pipeline/summarize_results.py data/sample/classification-outputs.jsonl
  python3 pipeline/summarize_results.py --published      # headline figures from the portfolio page
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def as_bool(v):
    if isinstance(v, bool):
        return v
    return str(v).strip().lower() in {"true", "1", "yes"}


def load(path: Path):
    if path.suffix == ".jsonl":
        return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def summarize(rows):
    tiers = Counter((r.get("tier") or "").strip() for r in rows)
    qualified = [r for r in rows if as_bool(r.get("is_mssp"))]
    core = Counter((r.get("core_service") or "").strip() for r in qualified)
    conf = Counter((r.get("classification_confidence") or "").strip() for r in rows)
    n = len(rows)
    print(f"companies classified : {n}")
    print(f"qualified (is_mssp)  : {len(qualified)}" + (f"  ({len(qualified) / n:.1%})" if n else ""))
    for tier in ("bullseye", "good", "disqualify"):
        print(f"  tier {tier:11s}: {tiers.get(tier, 0)}")
    print("core service (qualified):")
    for name, count in core.most_common():
        print(f"  {name or '(blank)':32s} {count}")
    print("confidence:", dict(conf))
    invalid = [r for r in rows if str(r.get("_valid", "True")).strip().lower() == "false"]
    if invalid:
        print(f"rows failing validation: {len(invalid)}")


def published():
    d = json.loads((ROOT / "demo" / "data.json").read_text())
    print("Published portfolio figures (aggregate)")
    print("  directory listings scraped : 20,256")
    print("  unique companies           : 8,732")
    print(f"  qualified providers        : {d['total']}  ({d['total'] / 8732:.1%} of unique companies)")
    print(f"  bullseye (pure play)       : {d['bullseye']}")
    print(f"  countries                  : {len(d['countryCounts'])}")
    print(f"  buying-committee contacts  : {d.get('people', 2422)}")
    print("  top countries:", ", ".join(f"{c} {n}" for c, n in d["countryCounts"][:5]))
    print("  committee roles:", ", ".join(f"{r} {n}" for r, n in d["roles"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?")
    ap.add_argument("--published", action="store_true")
    args = ap.parse_args()
    if args.published:
        published()
        return
    if not args.path:
        ap.error("path is required unless --published is used")
    summarize(load(Path(args.path)))


if __name__ == "__main__":
    main()
