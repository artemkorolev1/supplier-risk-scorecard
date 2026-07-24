# Phase 1 — Data Collection Pipeline Architecture

## Scope

A supplier name → raw structured data from 3 free public sources. No scoring, no NLP, no database. Delivered as a Jupyter notebook that imports modular Python collectors.

## Folder Structure

```
supplier-risk-scorecard/
├── src/
│   ├── __init__.py
│   ├── models.py              ← typed dataclasses for all I/O contracts
│   ├── pipeline.py            ← orchestrates all collectors
│   └── collectors/
│       ├── __init__.py
│       ├── base.py            ← abstract BaseCollector contract
│       ├── usa_spending.py    ← codeforamerica/usa_spending_python
│       ├── sec_edgar.py       ← dgunning/edgartools
│       └── google_news.py     ← kotartemiy/pygooglenews
├── notebooks/
│   └── phase1.ipynb           ← one cell per collector, displays raw results
├── tests/
│   ├── test_usa_spending.py
│   ├── test_sec_edgar.py
│   └── test_google_news.py
├── data/                      ← JSON output files (gitignored)
├── docs/
├── requirements.txt
└── pyproject.toml
```

This structure scales to future phases: new sources add a file in `collectors/`, scoring adds `src/scoring/`, the dashboard adds `src/dashboard/`.

## Collector Contract

```python
@dataclass
class SourceData:
    source_name: str
    company: str
    collected_at: datetime
    raw: dict
    summary: dict
    error: str | None = None

class BaseCollector(ABC):
    def __init__(self, company: str): ...
    @abstractmethod
    def collect(self) -> SourceData: ...
```

Every source implements exactly `collect() -> SourceData`. The contract never changes — adding a source is just writing one file.

## Module Design

### USAspending Collector
- **Library:** `codeforamerica/usa_spending_python` (BSD-3)
- **Flow:** company name → DUNS resolution → AwardSearch → top 20 awards
- **Output:** total obligations, contract count, active vs completed, agencies, NAICS codes

### SEC EDGAR Collector
- **Library:** `dgunning/edgartools` (MIT)
- **Flow:** company name → CIK lookup → latest 10-K → XBRL financials + section text
- **Output:** revenue, net income, filing date, legal case count, risk factors text, business description

### Google News Collector
- **Library:** `kotartemiy/pygooglenews` (MIT)
- **Flow:** company name → RSS search → top 20 articles
- **Output:** headlines, sources, dates, URLs, snippets

## Pipeline

`pipeline.py` runs all collectors and merges results:

```python
def run_pipeline(company: str) -> dict:
    results = {}
    for collector in [USAspendingCollector, SECEdgarCollector, GoogleNewsCollector]:
        results[collector.__name__] = collector(company).collect()
    return {"company": company, "sources": results}
```

## Notebook Integration

```python
# cell 1
from src.pipeline import run_pipeline

# cell 2 — run once
data = run_pipeline("Lockheed Martin")

# cell 3 — inspect USAspending
data["sources"]["USAspendingCollector"]

# cell 4 — inspect SEC EDGAR
data["sources"]["SECEdgarCollector"]

# cell 5 — inspect Google News
data["sources"]["GoogleNewsCollector"]
```

The notebook never contains business logic — only imports and display calls.

## Future-Proofing

| Phase | Addition | Structure |
|-------|----------|-----------|
| 2 | New sources | New file in `collectors/`, implements same contract |
| 2 | Scoring engine | New `src/scoring/` package, reads `SourceData` |
| 3 | Database | New `src/storage/` package |
| 3 | Dashboard | New `src/dashboard/` or separate frontend repo |

## Out of Scope (Phase 1)

- Sentiment analysis / NLP / keyword extraction
- Scoring or risk calculation
- Database or persistent storage
- Scheduled runs
- Entity resolution across sources
- Any paid or authenticated APIs
