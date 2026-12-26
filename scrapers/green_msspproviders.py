#!/usr/bin/env python3
"""
green_msspproviders.py — full scrape of msspproviders.io

Coverage guarantee: the sitemap enumerates every /provider/<slug>/ page, so we
iterate the sitemap (not on-page pagination) => no page can be missed.

Per profile we extract:
  - company_name : from JSON-LD (Organization.name) else <h1> else <title>
  - company_domain : the provider's own website (JSON-LD url / first external,
                     non-social, non-msspproviders link), reduced to a bare domain.

Output: one row per provider -> ../output/raw/msspproviders.csv
Columns: source, company_name, company_domain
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

SOURCE = "msspproviders.io"
SITEMAP = "https://msspproviders.io/sitemap.xml"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
HEADERS = {"User-Agent": UA}
OUT = pathlib.Path(__file__).resolve().parent.parent / "output" / "raw" / "msspproviders.csv"

# Hosts that are never the provider's own domain: social, analytics, CDNs, the
# directory itself. Used to reject non-company links in the fallback path.
JUNK_RE = re.compile(
    r"(facebook|twitter|x\.com|linkedin|instagram|youtube|tiktok|"
    r"google\.|googletagmanager|google-analytics|gstatic|googleapis|doubleclick|"
    r"cloudflare|jsdelivr|cdnjs|unpkg|fontawesome|grow\.me|gravatar|"
    r"schema\.org|w3\.org|soc2auditors\.io|msspproviders\.io)",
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


def provider_urls() -> list[str]:
    xml = get(SITEMAP)
    if not xml:
        sys.exit("FATAL: could not fetch sitemap")
    locs = re.findall(r"<loc>([^<]+)</loc>", xml, re.I)
    urls = [u.strip() for u in locs if "/provider/" in u and not u.rstrip("/").endswith("/provider")]
    # de-dup, stable order
    return sorted(set(urls))


def bare_domain(url: str) -> str:
    m = re.match(r"https?://([^/]+)", url.strip(), re.I)
    if not m:
        return ""
    return re.sub(r"^www\.", "", m.group(1).lower())


def _iter_ld_nodes(data):
    """Yield every dict node from a JSON-LD payload, walking @graph."""
    stack = [data]
    while stack:
        cur = stack.pop()
        if isinstance(cur, list):
            stack.extend(cur)
        elif isinstance(cur, dict):
            if "@graph" in cur and isinstance(cur["@graph"], list):
                stack.extend(cur["@graph"])
            yield cur


def parse_profile(url: str) -> tuple[str, str] | None:
    page = get(url)
    if not page:
        return None
    name, domain = "", ""

    # 1) JSON-LD Organization: name + sameAs (the provider's OWN site).
    #    Ignore `url` — on this site it points back to the directory page.
    for block in re.findall(r'<script[^>]+ld\+json[^>]*>(.*?)</script>', page, re.S | re.I):
        try:
            data = json.loads(block.strip())
        except json.JSONDecodeError:
            continue
        for node in _iter_ld_nodes(data):
            types = node.get("@type", "")
            types = types if isinstance(types, list) else [types]
            if "Organization" not in types and "ProfessionalService" not in types:
                continue
            if not name and node.get("name"):
                name = html.unescape(str(node["name"]).strip())
            same = node.get("sameAs", "")
            cands = same if isinstance(same, list) else [same]
            for c in cands:
                if c and not JUNK_RE.search(str(c)) and not domain:
                    domain = bare_domain(str(c))
                    break

    # 2) name fallbacks
    if not name:
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S | re.I)
        if h1:
            name = html.unescape(re.sub(r"<[^>]+>", "", h1.group(1)).strip())
    if not name:
        t = re.search(r"<title[^>]*>(.*?)</title>", page, re.S | re.I)
        if t:
            name = html.unescape(re.sub(r"\s*[|\-–].*$", "", t.group(1)).strip())

    # 3) domain fallback: first external link that isn't junk
    if not domain:
        for href in re.findall(r'href="(https?://[^"]+)"', page, re.I):
            if not JUNK_RE.search(href):
                domain = bare_domain(href)
                break

    if not name and not domain:
        return None
    return (name, domain)


def main() -> None:
    urls = provider_urls()
    print(f"[{SOURCE}] sitemap provider URLs: {len(urls)}")
    rows: list[tuple[str, str, str]] = []
    misses: list[str] = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(parse_profile, u): u for u in urls}
        for n, fut in enumerate(as_completed(futs), 1):
            u = futs[fut]
            res = fut.result()
            if res:
                rows.append((SOURCE, res[0], res[1]))
            else:
                misses.append(u)
            if n % 50 == 0:
                print(f"  ...{n}/{len(urls)}")

    # Retry pass: misses are almost always transient timeouts under concurrency.
    # Re-fetch them serially (kinder to the server) before accepting any as lost.
    if misses:
        print(f"  retrying {len(misses)} misses serially...")
        still: list[str] = []
        for u in misses:
            time.sleep(0.4)
            res = parse_profile(u)
            if res:
                rows.append((SOURCE, res[0], res[1]))
            else:
                still.append(u)
        misses = still
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source", "company_name", "company_domain"])
        w.writerows(sorted(set(rows)))
    print(f"[{SOURCE}] wrote {len(set(rows))} rows -> {OUT}")
    print(f"[{SOURCE}] fetch failures (no data): {len(misses)}")
    if misses:
        print("  e.g.", misses[:5])


if __name__ == "__main__":
    main()
