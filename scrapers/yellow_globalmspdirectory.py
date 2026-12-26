#!/usr/bin/env python3
"""
yellow_globalmspdirectory.py — globalmspdirectory.com via Yoast sitemaps.

REST API is auth-gated (401), but the Yoast sitemap set enumerates every
/msp-listing/<slug>/ profile (5 sitemap files, ~4k URLs) => complete coverage.
Each profile page carries the company website as an external link.

NOTE: this directory is MSPs at large, not MSSP-only. Rows are tagged
source=globalmspdirectory.com so the security filter can happen downstream.

Sponsor/furniture links removed by cross-page frequency (same trick as
discovermsps): a domain on >10% of profiles is site furniture.

Output: ../output/raw/globalmspdirectory.csv  (source,company_name,company_domain)
"""
from __future__ import annotations
import csv, html, pathlib, re, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

SOURCE = "globalmspdirectory.com"
BASE = "https://globalmspdirectory.com"
SITEMAPS = [f"{BASE}/msp-sitemap.xml"] + [f"{BASE}/msp-sitemap{i}.xml" for i in (2, 3, 4, 5)]
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
H = {"User-Agent": UA}
OUT = pathlib.Path(__file__).resolve().parent.parent / "output" / "raw" / "globalmspdirectory.csv"

JUNK_RE = re.compile(
    r"(facebook|twitter|x\.com|linkedin|instagram|youtube|tiktok|google\.|"
    r"googletagmanager|gstatic|googleapis|gravatar|wp\.com|globalmspdirectory|"
    r"cookiedatabase|fonts\.|wordpress|elementor|schema\.org|w3\.org)", re.I)


def get(url, tries=3):
    for i in range(tries):
        try:
            r = requests.get(url, headers=H, timeout=25)
            if r.status_code == 200:
                return r
        except requests.RequestException:
            pass
        time.sleep(1.5 * (i + 1))
    return None


def bare(url: str) -> str:
    m = re.match(r"https?://([^/]+)", url.strip(), re.I)
    return m.group(1).lower().removeprefix("www.") if m else ""


def listing_urls() -> list[str]:
    urls: set[str] = set()
    for sm in SITEMAPS:
        r = get(sm)
        if not r:
            print(f"WARN: sitemap fetch failed: {sm}")
            continue
        for loc in re.findall(r"<loc>([^<]+)</loc>", r.text):
            loc = loc.strip()
            if "/msp-listing/" in loc and not loc.rstrip("/").endswith("/msp-listing"):
                urls.add(loc)
    return sorted(urls)


def parse_profile(url: str) -> tuple[str, list[str]] | None:
    r = get(url)
    if not r:
        return None
    page = r.text
    name = ""
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S | re.I)
    if h1:
        name = html.unescape(re.sub(r"<[^>]+>", "", h1.group(1)).strip())
    if not name:
        t = re.search(r"<title[^>]*>(.*?)</title>", page, re.S | re.I)
        if t:
            name = html.unescape(re.sub(r"\s*[|\-–].*$", "", t.group(1)).strip())
    domains: list[str] = []
    for href in re.findall(r'href="(https?://[^"]+)"', page, re.I):
        if not JUNK_RE.search(href):
            d = bare(href)
            if d and d not in domains:
                domains.append(d)
    return (name, domains)


def main() -> None:
    urls = listing_urls()
    print(f"[{SOURCE}] profile URLs from sitemaps: {len(urls)}")
    results: dict[str, tuple[str, list[str]]] = {}
    fails: list[str] = []
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(parse_profile, u): u for u in urls}
        for n, fut in enumerate(as_completed(futs), 1):
            u = futs[fut]
            res = fut.result()
            if res:
                results[u] = res
            else:
                fails.append(u)
            if n % 250 == 0:
                print(f"  ...{n}/{len(urls)}")

    freq = Counter(d for _, ds in results.values() for d in set(ds))
    cutoff = max(3, int(len(results) * 0.10))
    furniture = {d for d, c in freq.items() if c > cutoff}
    if furniture:
        print(f"[{SOURCE}] dropping site-furniture domains ({len(furniture)}): {sorted(furniture)[:10]}...")

    rows = []
    for u, (name, ds) in results.items():
        clean = [d for d in ds if d not in furniture]
        rows.append((SOURCE, name, clean[0] if clean else ""))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source", "company_name", "company_domain"])
        w.writerows(sorted(set(rows)))
    missing = sum(1 for r in rows if not r[2])
    print(f"[{SOURCE}] wrote {len(set(rows))} rows ({missing} without domain, "
          f"{len(fails)} fetch failures) -> {OUT}")


if __name__ == "__main__":
    main()
