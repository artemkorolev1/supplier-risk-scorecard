# Phase 1 — Data Collector

## Goal

A single Python script that takes a company name, scrapes data from all
3 sources, and writes everything into one JSON file.

No scoring, no database, no dashboard. Just raw data in one place.

## Input / Output

```
Input:  python3 collect.py "Lockheed Martin"
Output: data/lockheed-martin.json
```

The output file groups all scraped data by source:

```json
{
  "company": "Lockheed Martin",
  "collected_at": "2026-07-24T01:00:00Z",
  "sources": {
    "usaspending": { ... },
    "sec_edgar": { ... },
    "google_news": { ... }
  }
}
```

## Sources

### 1. USAspending.gov
**What to scrape:** Contract awards for the supplier — total obligations,
contract count, active vs completed, NAICS codes, agencies.

**How:** Use `codeforamerica/usa_spending_python` (BSD-3-Clause) — the
official Python API wrapper. Query by supplier name, resolve to DUNS,
extract award summaries.

**Scope for Phase 1:** Top 20 recent contracts with amounts, dates,
status, agencies.

### 2. SEC EDGAR
**What to scrape:** Latest 10-K filing — revenue, net income, employees,
legal proceedings, risk factors text, business description.

**How:** Use `dgunning/edgartools` (MIT) — parse XBRL financials and
extract key sections from the 10-K.

**Scope for Phase 1:** Filing metadata (date, CIK), revenue/net income,
legal case count, risk factors keyword hits, business description.

### 3. Google News
**What to scrape:** Recent news articles mentioning the company.

**How:** Use `kotartemiy/pygooglenews` (MIT) — search by company name,
get headlines, sources, dates, URLs.

**Scope for Phase 1:** Last 30 days of articles, top 20 results with
title, source, date, link, snippet.

## Deliverable

- `collect.py` — the main script
- `requirements.txt` — dependencies
- `data/` — output folder (gitignored)
- Sample output for a test company to verify it works

## What This Is NOT (future phases)

- ❌ No scoring/risk calculation
- ❌ No database
- ❌ No dashboard or UI
- ❌ No scheduled runs
- ❌ No entity resolution across sources
