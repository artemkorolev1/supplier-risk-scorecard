# Data Sources

## Phase 1 — Core (3 sources)

Detailed strategy per source in linked reference docs.

### 1. USAspending.gov
- **Auth**: None
- **What it provides**: Federal contract awards, obligations, NAICS codes, agency breakdown
- **Best for**: Contract dependency, financial risk, price compliance
- **Categories**: Cost, Compliance, Strategic Value
- **API**: https://api.usaspending.gov/
- **Fields filled**: Federal Price Compliance, Contract Adherence, Federal Contract Value
- **Strategy**: All numeric — no NLP needed. See [usa-spending.md](usa-spending.md).

### 2. SEC EDGAR EFTS (Full-Text Search)
- **Auth**: User-Agent header (any browser string)
- **What it provides**: 10-K full-text search — risk disclosures, legal proceedings, R&D spending, revenue, business description
- **Best for**: Disclosure risk, regulatory, financial health
- **Categories**: Quality, Compliance, Responsiveness, Strategic Value
- **API**: https://efts.sec.gov/
- **Fields filled**: Quality concerns, Regulatory/Legal, Revenue, Employees (partial), R&D signal, Disputes/Lawsuits
- **Strategy**: Extractive summarization (Sumy) for risk factors + classification for R&D detection + structural parsing for legal text. See [sec-edgar.md](sec-edgar.md).

### 3. Google News RSS
- **Auth**: None
- **What it provides**: Up to 100 articles per query on any supplier
- **Best for**: Real-time events, recalls, sentiment
- **Categories**: Quality, Responsiveness, Compliance
- **Fields filled**: Recall events, Quality sentiment, News sentiment, Disputes search
- **Strategy**: Keyword-based topic classification + VADER sentiment. Deterministic, no GPU. See [google-news.md](google-news.md).

---

## Phase 2 — Future Sources (not yet building)

| # | Source | Auth | What It Gives |
|---|--------|------|---------------|
| 4 | GDELT Project | None | Global news events with geo-tags, tone scores |
| 5 | Wikidata | None | Revenue, employees, industry, HQ, certifications, sanctions |
| 6 | Wikipedia | None | Company summaries, infobox data |
| 7 | Open-Meteo | None | Weather forecast at any location |
| 8 | NOAA/NWS | None | Severe weather alerts |
| 9 | World Bank | None | LPI, GDP, trade indicators by country |
| 10 | FRED (St. Louis Fed) | Optional key | CPI, industrial production |
| 11 | BLS | Free key | PPI by industry, employment, wages |
| 12 | Census Bureau | Free key | Manufacturing shipments, inventories |
| 13 | Eurostat | None | EU consumer confidence, economic indicators |
