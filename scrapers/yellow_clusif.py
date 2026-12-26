#!/usr/bin/env python3
"""
yellow_clusif.py — CLUSIF member roster via open WP REST, providers only.

Honesty notes:
- CLUSIF's `society-member` post type is the association MEMBER roster, not a
  provider directory: it includes end-user companies (banks, insurers,
  hospitals, collectivités). We keep only provider-ish categories:
      esn (56) · audit-conseil (77) · editeur-de-logiciel (70)
- Member profiles expose NO website link, so company_domain is left EMPTY.
  Domains must be resolved downstream (Clay/enrichment).

Output: ../output/raw/clusif.csv  (source,company_name,company_domain)
"""
from __future__ import annotations
import csv, html, pathlib, re, time
import requests

BASE = "https://clusif.fr/wp-json/wp/v2"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
H = {"User-Agent": UA}
OUT = pathlib.Path(__file__).resolve().parent.parent / "output" / "raw" / "clusif.csv"

PROVIDER_SLUGS = ("esn", "audit-conseil", "editeur-de-logiciel")


def get(url, tries=3, **kw):
    for i in range(tries):
        try:
            r = requests.get(url, headers=H, timeout=25, **kw)
            if r.status_code == 200:
                return r
        except requests.RequestException:
            pass
        time.sleep(1.5 * (i + 1))
    return None


def term_ids() -> dict[int, str]:
    r = get(f"{BASE}/society_member_type", params={"per_page": 50})
    if not r:
        raise SystemExit("FATAL: taxonomy fetch failed")
    return {t["id"]: t["slug"] for t in r.json() if t["slug"] in PROVIDER_SLUGS}


def members(term_id: int) -> list[str]:
    out, page = [], 1
    while True:
        r = get(f"{BASE}/society-member",
                params={"per_page": 100, "page": page,
                        "society_member_type": term_id, "_fields": "title"})
        if not r:
            break
        batch = r.json()
        if not batch:
            break
        out.extend(html.unescape(b["title"]["rendered"]).strip() for b in batch)
        if page >= int(r.headers.get("X-WP-TotalPages", 1)):
            break
        page += 1
    return out


def main() -> None:
    rows = []
    for tid, slug in term_ids().items():
        names = members(tid)
        print(f"[clusif.fr] {slug}: {len(names)}")
        rows += [(f"clusif.fr ({slug})", n, "") for n in names]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source", "company_name", "company_domain"])
        w.writerows(sorted(set(rows)))
    print(f"[clusif.fr] wrote {len(set(rows))} rows (domains empty by design) -> {OUT}")


if __name__ == "__main__":
    main()
