#!/usr/bin/env python3
"""
green_cyberatlas.py — full scrape of cyberatlas.com.au (Australia cyber directory)

Coverage guarantee: the sitemap enumerates every /vendor/<slug> company page
(the /providers/* URLs are category/city pages, not companies). We iterate the
sitemap => no company missed.

Per vendor page:
  - company_name : Organization JSON-LD name, else <h1>, else <title>
  - company_domain : the "Visit website" link = first external, non-junk href.

NOTE: cyberatlas covers ALL AU cyber disciplines (pentest / GRC / MDR / MSSP),
so this is the full AU provider set; apply the client's fit-test downstream.

Output: ../output/raw/cyberatlas.csv  (source, company_name, company_domain)
"""
from __future__ import annotations
import csv
import re
import sys
import json
import time
import html
import pathlib
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

SOURCE = "cyberatlas.com.au"
SITEMAP = "https://cyberatlas.com.au/sitemap.xml"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
HEADERS = {"User-Agent": UA}
OUT = pathlib.Path(__file__).resolve().parent.parent / "output" / "raw" / "cyberatlas.csv"

JUNK_RE = re.compile(
    r"(facebook|twitter|x\.com|linkedin|instagram|youtube|tiktok|"
    r"google\.|googletagmanager|google-analytics|gstatic|googleapis|doubleclick|"
    r"cloudflare|jsdelivr|cdnjs|unpkg|fontawesome|grow\.me|gravatar|"
    r"schema\.org|w3\.org|cyberatlas\.com\.au)",
    re.I,
)


def get(url: str, tries: int = 3) -> str | None:
    for i in range(tries):
        try:
            r = requests.get(url, headers=HEADERS, timeout=25)
            if r.status_code == 200:
                return r.text
        except requests.RequestException:
            pass
        time.sleep(1.5 * (i + 1))
    return None


def vendor_urls() -> list[str]:
    xml = get(SITEMAP)
    if not xml:
        sys.exit("FATAL: could not fetch sitemap")
    locs = re.findall(r"<loc>([^<]+)</loc>", xml, re.I)
    urls = [u.strip() for u in locs if "/vendor/" in u]
    return sorted(set(urls))


def bare_domain(url: str) -> str:
    m = re.match(r"https?://([^/]+)", url.strip(), re.I)
    return re.sub(r"^www\.", "", m.group(1).lower()) if m else ""


def _iter_ld_nodes(data):
    stack = [data]
    while stack:
        cur = stack.pop()
        if isinstance(cur, list):
            stack.extend(cur)
        elif isinstance(cur, dict):
            if "@graph" in cur and isinstance(cur["@graph"], list):
                stack.extend(cur["@graph"])
            yield cur


def parse_vendor(url: str) -> tuple[str, str] | None:
    page = get(url)
    if not page:
        return None
    name, domain = "", ""

    for block in re.findall(r'<script[^>]+ld\+json[^>]*>(.*?)</script>', page, re.S | re.I):
        try:
            data = json.loads(block.strip())
        except json.JSONDecodeError:
            continue
        for node in _iter_ld_nodes(data):
            types = node.get("@type", "")
            types = types if isinstance(types, list) else [types]
            if "Organization" in types or "LocalBusiness" in types:
                if not name and node.get("name"):
                    name = html.unescape(str(node["name"]).strip())
                for key in ("sameAs", "url"):
                    v = node.get(key, "")
                    for c in (v if isinstance(v, list) else [v]):
                        if c and not JUNK_RE.search(str(c)) and not domain:
                            domain = bare_domain(str(c))
                            break

    if not name:
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S | re.I)
        if h1:
            name = html.unescape(re.sub(r"<[^>]+>", "", h1.group(1)).strip())
    if not name:
        t = re.search(r"<title[^>]*>(.*?)</title>", page, re.S | re.I)
        if t:
            name = html.unescape(re.sub(r"\s*[|\-–—].*$", "", t.group(1)).strip())

    # domain fallback: the "Visit website" link = first external non-junk href
    if not domain:
        for href in re.findall(r'href="(https?://[^"]+)"', page, re.I):
            if not JUNK_RE.search(href):
                domain = bare_domain(href)
                break

    if not name and not domain:
        return None
    return (name, domain)


def main() -> None:
    urls = vendor_urls()
    print(f"[{SOURCE}] sitemap vendor URLs: {len(urls)}")
    rows: list[tuple[str, str, str]] = []
    misses: list[str] = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(parse_vendor, u): u for u in urls}
        for n, fut in enumerate(as_completed(futs), 1):
            res = fut.result()
            (rows.append((SOURCE, res[0], res[1])) if res else misses.append(futs[fut]))
    if misses:
        print(f"  retrying {len(misses)} misses serially...")
        still: list[str] = []
        for u in misses:
            time.sleep(0.4)
            res = parse_vendor(u)
            (rows.append((SOURCE, res[0], res[1])) if res else still.append(u))
        misses = still

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source", "company_name", "company_domain"])
        w.writerows(sorted(set(rows)))
    print(f"[{SOURCE}] wrote {len(set(rows))} rows -> {OUT}")
    print(f"[{SOURCE}] unrecovered misses: {len(misses)} {misses[:5]}")


if __name__ == "__main__":
    main()
