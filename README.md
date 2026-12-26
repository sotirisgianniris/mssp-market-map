# MSSP Market Map and Buying Committees

With the team at Relevance, I helped build a total addressable market (TAM) map of **managed security service providers (MSSPs)** for a client, then mapped the people involved in buying decisions.

**Live case study and interactive globe:** https://sotirisgianniris.com/portfolio/market-map/

| listings scraped | unique companies | qualified MSSPs | pass rate | bullseye (pure play) | buying-committee contacts | countries |
| --- | --- | --- | --- | --- | --- | --- |
| 20,256 | 8,732 | 1,544 | 17.7% | 554 | 2,422 | 71 |

The client is not named, and no contact names or emails are included. The demo uses aggregate counts only.

## What the project does

1. **Scrape.** Nine security and MSP directories were scraped in full with Python scrapers, Apify and Firecrawl: 20,256 listings.
2. **Merge.** Listings were de-duplicated by bare domain, domains resolved and geography scoped: 8,732 unique companies. Every row keeps the list of directories it came from.
3. **Gate.** An AI rubric read each company's own website and LinkedIn and answered one question: does it run managed security (SOC, MDR, incident response) for clients? 1,544 passed.
4. **Tier and describe.** Survivors were split into `bullseye` (security-only pure plays) and `good` (broader firms that genuinely run managed security) and described on a fixed vocabulary of services, industries, certifications and customer sizes.
5. **Buying committee.** 2,422 contacts at qualified companies were judged by job title, relative to company size and the rest of the roster, into economic buyer, technical evaluator, finance/procurement and end user.
6. **Deliver.** Results were published as an interactive map on Cloudflare Workers. The portfolio page shows the country globe, funnel, source quality and role counts.

The compression is the point: directory listings are noisy, and the qualified list is what a sales team can actually work.

## Architecture

```mermaid
flowchart LR
  D1[Directory sites<br/>sitemaps, WP REST APIs] --> S[scrapers/*.py<br/>one scraper per source]
  D2[JS-heavy directories] --> A[Apify / Firecrawl runs]
  S --> RAW[(output/raw/*.csv<br/>source, name, domain)]
  A --> RAW
  RAW --> M[scrapers/merge.py<br/>domain normalization,<br/>dedupe, source tracking]
  M --> U[(unique companies<br/>8,732)]
  U --> E[Website + LinkedIn evidence<br/>Firecrawl / enrichment]
  E --> G{AI gate<br/>rubric/classification}
  G -->|is_mssp = false| X[(disqualified<br/>kept for review)]
  G -->|bullseye / good| Q[(qualified MSSPs<br/>1,544)]
  Q --> N[normalize_output.py +<br/>validate_output.py]
  Q --> P[Contact discovery<br/>Clay / Prospeo]
  P --> B[Buying-committee rubric<br/>rubric/buying-committee]
  B --> V[validate_personas.py]
  N --> W[Interactive market map<br/>Cloudflare Workers]
  V --> W
```

## Repository layout

```
scrapers/
  green_*.py, yellow_*.py   directory scrapers (sitemap, JSON-LD and WordPress REST extraction)
  merge.py                  dedupe per-source CSVs into one company list
  requirements.txt
rubric/classification/      company gate: doctrine, output contract, enums, JSON schema, runtime prompt,
                            normalize_output.py, validate_output.py
rubric/buying-committee/    committee rubric: doctrine, output contract, schemas, validate_personas.py
pipeline/summarize_results.py  tier, core-service and published-figure summaries
data/sample/                synthetic companies, fictional domains, example classifier outputs
demo/                       the public case study, globe and aggregate data
tests/test_pipeline.py      offline checks on the synthetic sample
```

## Run it

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

# Merge the sample directory exports (the real scrapers write to output/raw/)
mkdir -p output && cp -r data/sample/raw output/raw
python3 scrapers/merge.py

# Normalize a Clay export and validate classifier outputs
python3 rubric/classification/normalize_output.py data/sample/clay-export-sample.csv -o output/clay-export-sample.normalized.csv
python3 rubric/classification/validate_output.py data/sample/classification-outputs.jsonl
python3 rubric/buying-committee/validate_personas.py data/sample/committee-outputs.jsonl

# Summaries
python3 pipeline/summarize_results.py output/clay-export-sample.normalized.csv
python3 pipeline/summarize_results.py --published

# Open the case study
python3 -m http.server 8000 --directory demo
```

To scrape live directories, run the scripts in `scrapers/`. They make real HTTP requests to public directory sites, so check each site's terms and robots rules first.

Run the offline tests:

```sh
python3 -m unittest discover -s tests -v
```

## Data and privacy

- The client name, the production company database, contact names, titles tied to people, emails and LinkedIn URLs are **not** included.
- The rubric documents are the working versions with the client identifier replaced by a neutral label.
- `data/sample/` is fictional: invented companies on the reserved `example.com` domain.
- `demo/data.json` holds the aggregate counts the live portfolio page serves.

## Notes

- Six of the nine directory scrapers are included. The other three sources were collected with Apify and Firecrawl configurations that are not part of this copy.
- Rubric documents reference a few internal companion files (precedence canon, field guide) that are not included.
