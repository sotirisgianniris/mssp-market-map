#!/usr/bin/env python3
"""
yellow_discovermsps.py — discovermsps.com free MSSP set via open WP REST.

Coverage guarantee: WP REST reports X-WP-Total=67 for post type `mssps`;
we page through all of them, then fetch each profile page for the company
website. (The "25,000 contacts" headline is a separate paid product that is
NOT served by this API — 67 is the complete public set.)

Sponsor-link noise (same marketing-agency links on every profile) is removed
by frequency: any domain appearing on >20% of profiles is site furniture,
not a company website.

Output: ../output/raw/discovermsps.csv  (source,company_name,company_domain)
"""
from __future__ import annotations
import csv, html, pathlib, re, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

SOURCE = "discovermsps.com"
API = "https://discovermsps.com/wp-json/wp/v2/mssps"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
H = {"User-Agent": UA}
OUT = pathlib.Path(__file__).resolve().parent.parent / "output" / "raw" / "discovermsps.csv"

JUNK_RE = re.compile(
    r"(facebook|twitter|x\.com|linkedin|instagram|youtube|tiktok|google\.|"
    r"googletagmanager|gstatic|googleapis|gravatar|wp\.com|discovermsps|"
    r"cookiedatabase|fonts\.)", re.I)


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


def bare(url: str) -> str:
    m = re.match(r"https?://([^/]+)", url.strip(), re.I)
    return m.group(1).lower().removeprefix("www.") if m else ""


def rest_records() -> list[dict]:
    recs, page = [], 1
    while True:
        r = get(API, params={"per_page": 100, "page": page, "_fields": "title,link"})
        if not r:
            break
        batch = r.json()
        if not batch:
            break
        recs.extend(batch)
        total_pages = int(r.headers.get("X-WP-TotalPages", 1))
        if page >= total_pages or len(batch) < 100:
            break
        page += 1
    return recs


def profile_domains(url: str) -> list[str]:
    r = get(url)
    if not r:
        return []
    out = []
    for href in re.findall(r'href="(https?://[^"]+)"', r.text, re.I):
        if not JUNK_RE.search(href):
            d = bare(href)
            if d and d not in out:
                out.append(d)
    return out


def main() -> None:
    recs = rest_records()
    print(f"[{SOURCE}] REST records: {len(recs)}")
    per_page: dict[str, list[str]] = {}
    names: dict[str, str] = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(profile_domains, r["link"]): r for r in recs}
        for fut in as_completed(futs):
            r = futs[fut]
            name = html.unescape(r["title"]["rendered"]).strip()
            per_page[r["link"]] = fut.result()
            names[r["link"]] = name

    # frequency filter: site-wide sponsor domains appear on many profiles
    freq = Counter(d for ds in per_page.values() for d in set(ds))
    cutoff = max(2, int(len(per_page) * 0.2))
    furniture = {d for d, c in freq.items() if c > cutoff}
    if furniture:
        print(f"[{SOURCE}] dropping site-furniture domains: {sorted(furniture)}")

    rows = []
    for link, ds in per_page.items():
        clean = [d for d in ds if d not in furniture]
        rows.append((SOURCE, names[link], clean[0] if clean else ""))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source", "company_name", "company_domain"])
        w.writerows(sorted(set(rows)))
    missing = sum(1 for r in rows if not r[2])
    print(f"[{SOURCE}] wrote {len(set(rows))} rows ({missing} without domain) -> {OUT}")


if __name__ == "__main__":
    main()
