# Supplier External Risk Scorecard

Aggregate free public APIs to produce a supplier risk scorecard using
only external data — no paid subscriptions, no internal ERP.

## Phase 1 — Data Collector

Single script that takes a company name and scrapes 3 sources:

| Source | Data |
|--------|------|
| **USAspending.gov** | Federal contracts, obligations, agencies |
| **SEC EDGAR** | 10-K filings — revenue, legal, risk factors |
| **Google News** | Recent news articles, headlines, sources |

Output: one JSON file with all data grouped by source.

## Project Structure

```
supplier-risk-scorecard/
├── collect.py              ← main scraper script
├── requirements.txt        ← Python dependencies
├── data/                   ← output files (gitignored)
├── docs/
│   ├── project-overview.md
│   ├── specs/
│   ├── plans/
│   ├── research/
│   ├── architecture/
│   ├── decisions/
│   └── handoffs/
└── README.md
```

## Usage

```
pip install -r requirements.txt
python collect.py "Lockheed Martin"
```

## License

MIT
