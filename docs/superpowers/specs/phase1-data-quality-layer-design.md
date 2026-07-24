# Phase 1 — Data Quality Layer Design

## Problem

The current pipeline collects raw data from 3 sources (USAspending, SEC EDGAR,
Google News) and outputs per-source `SourceData` objects with `raw` and
`summary` dicts. There is no validation that the collected data is complete,
structurally sound, or within expected ranges. As we add more sources, this
gap compounds — bad data silently propagates into downstream scoring.

## Goal

Add a Pandera-based validation layer that checks each collector's raw output
against a per-source data contract. The layer reports what's good and what's
broken without blocking the pipeline.

Not in scope: scoring engine, cross-source entity resolution, persistent
storage.

## Approach

Per-collector Pandera `DataFrameModel` schemas. Each collector's raw data is
flattened to a DataFrame and validated against its model. Validation runs in
lazy mode — all errors are collected and reported, nothing blocks.

## Architecture

```
collect.py / notebook
       │
       ▼
  run_pipeline()
       │
       ├── USAspendingCollector  ── raw (recipient dict + awards list)
       ├── SECEdgarCollector     ── raw (flat record dict)
       └── GoogleNewsCollector  ── raw (articles list)
       │
       ▼
  quality.check(results)
       │
       ├── USAwardSchema    (DataFrame per award)
       ├── SECFilingSchema  (single-row DataFrame)
       └── GoogleArticleSchema (DataFrame per article)
       │
       ▼
  QualityReport (per source)
       ├── passed: bool
       ├── errors: list[SchemaError]
       ├── completeness: float
       └── freshness_days: int | None
```

## Module Layout

```
src/quality/
├── __init__.py          # public API: check(results) -> dict[str, QualityReport]
├── schemas.py           # Pandera DataFrameModel classes
└── report.py            # QualityReport dataclass, check() implementation
```

## Schema Definitions

### USAwardSchema (USAspending)

Raw structure: `{"recipient": {...}, "awards": [{...}]}`

Flatten `awards` into a DataFrame with columns:
- `award_id` (str, nullable)
- `recipient_name` (str, nullable)
- `funding_agency` (str, nullable)
- `awarding_agency` (str, nullable)
- `total_obligation` (float, nullable, ge=0)
- `naics_code` (str, nullable)
- `end_date` (str — date format check, nullable)

Additional checks:
- At least one award exists if recipient was found
- `total_obligation` sum matches expected precision

### SECFilingSchema (SEC EDGAR)

Raw structure: `{"cik": ..., "company_name": ..., "filing_date": ..., ...}`

Single-row DataFrame with columns:
- `cik` (int, required)
- `company_name` (str, required)
- `tickers` (str, nullable)
- `sic` (int, nullable)
- `industry` (str, nullable)
- `filing_date` (str — date format check, required)
- `period_of_report` (str, nullable)
- `revenue` (float, nullable, ge=0)
- `net_income` (float, nullable — can be negative)
- `risk_factors` (str, nullable, min_length > 0)
- `business_description` (str, nullable)
- `legal_proceedings` (str, nullable)
- `legal_case_count` (int, ge=0)

### GoogleArticleSchema (Google News)

Raw structure: `{"entries": [{"title": ..., "source": ..., ...}]}`

Flatten `entries` into a DataFrame with columns:
- `title` (str, required)
- `source` (str, nullable)
- `published` (str — date format check, nullable)
- `link` (str, nullable)
- `snippet` (str, nullable)

Additional checks:
- At least one article returned
- No duplicate titles within the same run

## QualityReport Dataclass

```python
@dataclass
class QualityReport:
    source_name: str
    company: str
    collected_at: datetime
    passed: bool
    errors: list[dict]          # [{"field": ..., "check": ..., "value": ..., "error": ...}]
    completeness: float          # 0.0–1.0: ratio of non-null fields to expected
    row_count: int               # for list-based data; 1 for single-record sources
    freshness_days: float | None # days since data was published/filed; None if unknown
```

## Integration Points

1. **`collect.py`**: Call `quality.check()` after `run_pipeline()`, print report
   alongside raw data
2. **`notebooks/phase1.ipynb`**: Add a cell that runs quality check and displays
   per-source report
3. **`pipeline.py`**: Optional — `run_pipeline()` could accept a `validate=True`
   flag to attach quality reports to its output

## Testing

- Unit tests for each schema: valid DataFrame passes, invalid values fail
- Test edge cases: empty award list, missing fields, None values, extreme values
- Test `QualityReport` aggregation: partial failures produce correct `passed`
  and `errors`
- Use Pandera's built-in `hypothesis` strategies for property-based testing

## Future Considerations

- When Phase 2 adds sources (GDELT, Wikidata, etc.), each new collector gets its
  own `DataFrameModel` in `schemas.py`
- Cross-source checks (e.g. same company name found in all sources) can be
  added as a later layer without modifying per-source schemas
- Schema persistence: Pandera supports YAML/JSON import/export — useful if
  schemas need to live outside code
