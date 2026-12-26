#!/usr/bin/env python3
"""
merge.py — unify every per-source CSV in ../output/raw/ into one deduped file.

Reads:  ../output/raw/*.csv   (each: source, company_name, company_domain)
Writes: ../output/mssp_directories.csv

Dedup rule: one row per company_domain (lowercased, bare). When the same domain
appears in multiple directories we KEEP it once and record every source that had
it (semicolon-joined) — so the file is unified + all-inclusive with no domain
counted twice. Rows with no domain are kept, keyed by lowercased name, so nothing
is silently dropped.
"""
from __future__ import annotations
import csv
import re
import glob
import pathlib

RAW = pathlib.Path(__file__).resolve().parent.parent / "output" / "raw"
OUT = pathlib.Path(__file__).resolve().parent.parent / "output" / "mssp_directories.csv"


def norm_domain(d: str) -> str:
    d = (d or "").strip().lower()
    d = re.sub(r"^www\.", "", d.split("/")[0])
    return d


def main() -> None:
    # keyed store: key -> {"name":..., "domain":..., "sources": set()}
    store: dict[str, dict] = {}
    per_source: dict[str, int] = {}
    files = sorted(glob.glob(str(RAW / "*.csv")))
    if not files:
        print("no raw CSVs found in", RAW)
        return

    for fp in files:
        with open(fp, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                src = (row.get("source") or "").strip()
                name = (row.get("company_name") or "").strip()
                dom = norm_domain(row.get("company_domain", ""))
                if not name and not dom:
                    continue
                per_source[src] = per_source.get(src, 0) + 1
                key = dom if dom else f"name::{name.lower()}"
                rec = store.setdefault(key, {"name": name, "domain": dom, "sources": set()})
                rec["sources"].add(src)
                # prefer a longer / non-empty name if the first was blank
                if len(name) > len(rec["name"]):
                    rec["name"] = name

    # fold names-only rows into an existing domain row with the same name
    # (light normalization: lowercase, strip punctuation + legal suffixes)
    def norm_name(n: str) -> str:
        s = re.sub(r"[^a-z0-9]+", " ", n.lower()).strip()
        s = re.sub(r"\b(inc|llc|ltd|limited|gmbh|sas|sarl|srl|bv|ab|plc|corp|"
                   r"corporation|company|group)\b", "", s)
        return re.sub(r"\s+", " ", s).strip()

    by_name = {norm_name(r["name"]): r for r in store.values() if r["domain"]}
    folded = 0
    for key in [k for k in store if k.startswith("name::")]:
        rec = store[key]
        tgt = by_name.get(norm_name(rec["name"]))
        if tgt is not None:
            tgt["sources"] |= rec["sources"]
            del store[key]
            folded += 1
    if folded:
        print(f"folded {folded} names-only rows into existing domain rows")

    rows = sorted(store.values(), key=lambda r: (r["domain"] or "~", r["name"].lower()))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source", "company_name", "company_domain"])
        for r in rows:
            w.writerow(["; ".join(sorted(r["sources"])), r["name"], r["domain"]])

    total_in = sum(per_source.values())
    print("=== per-source rows ingested ===")
    for s, c in sorted(per_source.items()):
        print(f"  {s:32s} {c}")
    print(f"total ingested rows : {total_in}")
    print(f"unique companies    : {len(rows)}")
    print(f"  with a domain     : {sum(1 for r in rows if r['domain'])}")
    print(f"  no domain (byname): {sum(1 for r in rows if not r['domain'])}")
    print(f"wrote -> {OUT}")


if __name__ == "__main__":
    main()
