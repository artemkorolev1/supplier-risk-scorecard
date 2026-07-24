# Supplier External Risk Scorecard

Assess potential and existing suppliers using only free public data — no paid subscriptions, no internal ERP access.

## Problem

Supply chain risk management is dominated by expensive enterprise platforms costing $50K–$500K per year — Resilinc, Interos, Everstream, D&B. Small and mid-size companies can't afford them, so they rely on manual spreadsheet tracking or blind trust in suppliers. Even the paid platforms are black boxes — you get a score with no way to verify it.

We're building a transparent, low-cost alternative: type a supplier name and get a structured risk profile across 6 categories, with every score backed by a live data source URL.

### The 8 Supplier Risks (CIPS / ASCM / ISO 31000)

- **R1 — Financial** — Insolvency, cost distress
- **R2 — Operational** — Late delivery, quality defects, capacity gaps
- **R3 — Concentration** — Single-customer/product/supplier dependency
- **R4 — Geopolitical** — Sanctions, trade restrictions, natural disasters
- **R5 — Compliance / Legal** — Regulatory violations, hidden ownership
- **R6 — Reputational** — Scandal, ethics failure
- **R7 — Cybersecurity** — Breaches, weak access controls
- **R8 — Contractual** — Unfavorable terms, sole-source lock-in

Phase 1 addresses R1–R5 (and partially R8) via USAspending + SEC EDGAR + Google News. R6–R7 require additional sources.

## Phase 1 — Data Collection

Single CLI script that takes a company name and scrapes 3 public sources:

| Source | Data |
|---------------------------|-----------------------------------------------|
| **USAspending.gov** | Federal contracts, obligations, agencies |
| **SEC EDGAR** | 10-K filings — revenue, legal, risk factors |
| **Google News** | Recent news articles, headlines, sources |

Output: bronze/silver JSON files per source with optional Pandera schema validation.

## Architecture

![Architecture Diagram](docs/drawings/architecture-diagram.png)

Left-to-right flow: input → pipeline → processing → output. Data flows from 3 external APIs through their collectors, converges into SourceData, then unconditionally to Bronze, optionally through Quality→Silver validation, and finally to CLI output.

Open the [interactive HTML version](docs/drawings/architecture-diagram.html) for zoom/export (Copy, PNG, PDF).

## Project Structure

```
supplier-risk-scorecard/
├── collect.py                  ← CLI entry point (argparse)
├── src/
│   ├── pipeline.py             ← Orchestrator (run_pipeline)
│   ├── models.py               ← SourceData dataclass
│   ├── collectors/
│   │   ├── base.py             ← Abstract BaseCollector
│   │   ├── usa_spending.py     ← USAspending.gov API wrapper
│   │   ├── sec_edgar.py        ← SEC EDGAR 10-K parser
│   │   └── google_news.py      ← Google News RSS scraper
│   └── quality/
│       ├── report.py           ← QualityReport + validation
│       └── schemas.py          ← Pandera DataFrame schemas
├── tests/                      ← Pytest test suite
├── data/                       ← Bronze/silver output (gitignored)
└── docs/
    ├── drawings/               ← Architecture diagrams
    ├── references/             ← Data source reference cards
    ├── plans/                  ← Implementation plans
    └── superpowers/            ← Specs and design docs
```

## Usage

```bash
pip install -r requirements.txt
python collect.py "Lockheed Martin" --validate
```

Without `--validate`, the script saves raw bronze JSON only. With `--validate`, it runs Pandera schema checks and writes validated silver JSON.

## License

MIT
