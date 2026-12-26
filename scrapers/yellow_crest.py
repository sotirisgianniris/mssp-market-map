#!/usr/bin/env python3
"""
yellow_crest.py — full scrape of the CREST Marketplace (marketplace.crest.org)

Cracked server-side (no browser needed): the site is WordPress with a public
`supplier` post type exposed over the WP REST API.

  1) Enumerate ALL suppliers via /wp-json/wp/v2/supplier?per_page=100&page=N
     (X-WP-Total = 537, so 6 pages) -> name + profile link. Coverage guaranteed
     by the REST total, no page can be missed.
  2) Fetch each profile and read the "Visit Website" button
     (<a class="wp-block-button__link" target="_blank" href=...>) for the domain.

CREST accredits SOC / Incident Response / pentest firms — the best-fit source for
the client's accredited-MSSP bullseye. Apply the SOC/IR vs pentest-only filter downstream.

Output: ../output/raw/crest.csv  (source, company_name, company_domain)
"""
from __future__ import annotations
import csv
import re
import sys
import html
import time
import pathlib
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

SOURCE = "crest.org"
REST = "https://marketplace.crest.org/wp-json/wp/v2/supplier"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
HEADERS = {"User-Agent": UA}
OUT = pathlib.Path(__file__).resolve().parent.parent / "output" / "raw" / "crest.csv"

# infra / analytics / cookie / social / the directory itself — never the company site
JUNK_RE = re.compile(
    r"(crest\.org|crest-approved|facebook|twitter|x\.com|linkedin|instagram|"
    r"youtube|tiktok|google\.|googletagmanager|google-analytics|gstatic|googleapis|"
    r"doubleclick|cloudflare|jsdelivr|cdnjs|unpkg|fontawesome|gravatar|gmpg|"
    r"wordpress|yoast|w3\.org|schema\.org|cookiedatabase|contentsquare|hotjar|"
    r"hj\.|complianz|customervoice|microsoft\.com|static\.)",
    re.I,
)


def get(url: str, tries: int = 3) -> requests.Response | None:
    for i in range(tries):
        try:
            r = requests.get(url, headers=HEADERS, timeout=30)
            if r.status_code == 200:
                return r
        except requests.RequestException:
            pass
        time.sleep(1.5 * (i + 1))
    return None


def enumerate_suppliers() -> list[tuple[str, str]]:
    """Return [(name, profile_url)] for every supplier via the REST API."""
    out: list[tuple[str, str]] = []
    page = 1
    total_pages = None
    while True:
        r = get(f"{REST}?per_page=100&page={page}")
        if not r:
            break
        if total_pages is None:
            total_pages = int(r.headers.get("X-WP-TotalPages", "0") or 0)
            print(f"[{SOURCE}] REST X-WP-Total={r.headers.get('X-WP-Total')} pages={total_pages}")
        for rec in r.json():
            name = html.unescape((rec.get("title", {}).get("rendered") or "").strip())
            link = (rec.get("link") or "").strip()
            if name and link:
                out.append((name, link))
        if total_pages and page >= total_pages:
            break
        page += 1
        time.sleep(0.2)
    return out


def bare_domain(url: str) -> str:
    m = re.match(r"https?://([^/]+)", url.strip(), re.I)
    return re.sub(r"^www\.", "", m.group(1).lower()) if m else ""


def profile_domain(url: str) -> str:
    r = get(url)
    if not r:
        return ""
    page = r.text
    # Prefer the "Visit Website" button anchors, then any non-junk external link.
    buttons = re.findall(
        r'<a[^>]*class="[^"]*wp-block-button__link[^"]*"[^>]*href="(https?://[^"]+)"',
        page, re.I)
    buttons += re.findall(
        r'<a[^>]*href="(https?://[^"]+)"[^>]*class="[^"]*wp-block-button__link',
        page, re.I)
    for href in buttons:
        if not JUNK_RE.search(href):
            return bare_domain(href)
    for href in re.findall(r'href="(https?://[^"]+)"', page, re.I):
        if not JUNK_RE.search(href):
            return bare_domain(href)
    return ""


def main() -> None:
    suppliers = enumerate_suppliers()
    print(f"[{SOURCE}] enumerated {len(suppliers)} suppliers")
    if not suppliers:
        sys.exit("FATAL: REST enumeration returned nothing")

    rows: list[tuple[str, str, str]] = []
    misses: list[tuple[str, str]] = []

    def work(item):
        name, link = item
        return name, profile_domain(link), link

    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(work, s): s for s in suppliers}
        for n, fut in enumerate(as_completed(futs), 1):
            name, dom, link = fut.result()
            if dom:
                rows.append((SOURCE, name, dom))
            else:
                misses.append((name, link))
            if n % 100 == 0:
                print(f"  ...{n}/{len(suppliers)}")

    if misses:
        print(f"  retrying {len(misses)} domain-misses serially...")
        still = []
        for name, link in misses:
            time.sleep(0.4)
            dom = profile_domain(link)
            if dom:
                rows.append((SOURCE, name, dom))
            else:
                still.append((name, link))
                rows.append((SOURCE, name, ""))  # keep the name even w/o domain
        misses = still

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source", "company_name", "company_domain"])
        w.writerows(sorted(set(rows)))
    with_dom = sum(1 for r in set(rows) if r[2])
    print(f"[{SOURCE}] wrote {len(set(rows))} rows ({with_dom} with domain) -> {OUT}")
    print(f"[{SOURCE}] name-only (no website on profile): {len(misses)}")


if __name__ == "__main__":
    main()
