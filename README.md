# MSSP Market Map and Buying Committees

I worked with the team at Relevance to build a total addressable market map of managed security service providers (MSSPs), then identify the people involved in buying decisions.

[Live case study and interactive globe](https://sotirisgianniris.com/portfolio/market-map/)

## How we built it

1. Collected 20,256 listings across nine directories using Python scrapers, Apify, and Firecrawl. Domain resolution and deduplication brought the list to 8,732 companies.
2. Applied a website-evidence rubric to check which companies actually provide managed security. 1,544 passed, or 17.7% of the deduplicated list.
3. Mapped 2,422 contacts to buying-committee roles using job titles and company size.

The browser demo includes a country-level globe, qualification funnel, source pass rates, and aggregate role counts. `data.json` contains aggregate counts. `app.js` renders the charts and `globe.js` renders the globe using D3 and public geometry.

## Run locally

```sh
python3 -m http.server 8000
```

Open [localhost:8000](http://localhost:8000). The globe loads D3 and geographic boundaries from a CDN.
