# Phase 1 — Data Quality Layer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a Pandera-based validation layer that checks each collector's raw output against per-source data contracts and reports results without blocking the pipeline.

**Architecture:** Per-collector Pandera `DataFrameModel` schemas validate flattened DataFrames from each collector's raw dict. A `check()` function iterates over all `SourceData` results, validates each against its schema, and returns `dict[str, QualityReport]`. Validation runs in lazy mode — all errors collected, nothing blocks.

**Tech Stack:** Python 3.10+, Pandera, pandas

## Global Constraints

- Add `pandera` and `pandas` to `requirements.txt` and `pyproject.toml`
- All schemas live in `src/quality/schemas.py`
- All report logic lives in `src/quality/report.py`
- Public API in `src/quality/__init__.py`: `check(results) -> dict[str, QualityReport]`
- Tests in `tests/test_quality.py`
- Following existing codebase patterns (dataclasses, typing, etc.)

---

### Task 1: Add dependencies and create schema module

**Files:**
- Modify: `requirements.txt`
- Modify: `pyproject.toml`
- Create: `src/quality/__init__.py`
- Create: `src/quality/schemas.py`
- Test: `tests/test_quality.py`

**Interfaces:**
- Consumes: Collector `SourceData.raw` dict structures (USAspending: `{"recipient": {...}, "awards": [...]}`, SEC: flat dict, Google News: `{"entries": [...]}`)
- Produces: `USAwardSchema`, `SECFilingSchema`, `GoogleArticleSchema` — each a Pandera `DataFrameModel`

- [ ] **Step 1: Add dependencies**

Edit `requirements.txt`:
```
pandera
pandas
```

Edit `pyproject.toml`, add `"pandera"` and `"pandas"` to the `dependencies` list.

- [ ] **Step 2: Create `src/quality/schemas.py`**

```python
from pandera import DataFrameModel, Field


class USAwardSchema(DataFrameModel):
    award_id: str = Field(nullable=True)
    recipient_name: str = Field(nullable=True)
    funding_agency: str = Field(nullable=True)
    awarding_agency: str = Field(nullable=True)
    total_obligation: float = Field(nullable=True, ge=0)
    naics_code: str = Field(nullable=True)
    end_date: str = Field(nullable=True)


class SECFilingSchema(DataFrameModel):
    cik: int = Field(required=True)
    company_name: str = Field(required=True)
    tickers: str = Field(nullable=True)
    sic: int = Field(nullable=True)
    industry: str = Field(nullable=True)
    filing_date: str = Field(required=True)
    period_of_report: str = Field(nullable=True)
    revenue: float = Field(nullable=True, ge=0)
    net_income: float = Field(nullable=True)
    risk_factors: str = Field(nullable=True)
    business_description: str = Field(nullable=True)
    legal_proceedings: str = Field(nullable=True)
    legal_case_count: int = Field(ge=0)


class GoogleArticleSchema(DataFrameModel):
    title: str = Field(required=True)
    source: str = Field(nullable=True)
    published: str = Field(nullable=True)
    link: str = Field(nullable=True)
    snippet: str = Field(nullable=True)
```

- [ ] **Step 3: Create `src/quality/__init__.py`**

```python
from src.quality.report import QualityReport, check

__all__ = ["QualityReport", "check"]
```

This is a stub — the actual `check()` will be defined in Task 2. Import will work once both files exist.

- [ ] **Step 4: Create `tests/test_quality.py` with schema tests**

```python
import pandas as pd
import pytest
from pandera.errors import SchemaErrors

from src.quality.schemas import USAwardSchema, SECFilingSchema, GoogleArticleSchema


class TestUSAwardSchema:
    def test_valid_dataframe_passes(self):
        df = pd.DataFrame({
            "award_id": ["ABC-123"],
            "recipient_name": ["Test Corp"],
            "funding_agency": ["DOD"],
            "awarding_agency": ["Navy"],
            "total_obligation": [500000.0],
            "naics_code": ["336411"],
            "end_date": ["2026-12-31"],
        })
        validated = USAwardSchema.validate(df, lazy=True)
        assert len(validated) == 1

    def test_negative_obligation_fails(self):
        df = pd.DataFrame({
            "award_id": ["ABC-123"],
            "recipient_name": ["Test Corp"],
            "funding_agency": ["DOD"],
            "awarding_agency": ["Navy"],
            "total_obligation": [-100.0],
            "naics_code": ["336411"],
            "end_date": ["2026-12-31"],
        })
        with pytest.raises(SchemaErrors):
            USAwardSchema.validate(df, lazy=True)

    def test_empty_award_list_passes(self):
        df = pd.DataFrame({c: pd.Series(dtype=object) for c in [
            "award_id", "recipient_name", "funding_agency", "awarding_agency",
            "total_obligation", "naics_code", "end_date",
        ]})
        df["total_obligation"] = df["total_obligation"].astype(float)
        validated = USAwardSchema.validate(df, lazy=True)
        assert len(validated) == 0

    def test_nullable_fields_accept_none(self):
        df = pd.DataFrame({
            "award_id": [None],
            "recipient_name": [None],
            "funding_agency": [None],
            "awarding_agency": [None],
            "total_obligation": [None],
            "naics_code": [None],
            "end_date": [None],
        })
        validated = USAwardSchema.validate(df, lazy=True)
        assert len(validated) == 1


class TestSECFilingSchema:
    def test_valid_dataframe_passes(self):
        df = pd.DataFrame([{
            "cik": 1000045,
            "company_name": "NICOLETA BRANDS INC",
            "tickers": "NBRANDS",
            "sic": 2024,
            "industry": "Ice Cream & Frozen Desserts",
            "filing_date": "2026-02-28",
            "period_of_report": "2025-12-31",
            "revenue": 50000000.0,
            "net_income": 2000000.0,
            "risk_factors": "Some risk factors text here",
            "business_description": "We make ice cream",
            "legal_proceedings": "No material proceedings",
            "legal_case_count": 0,
        }])
        validated = SECFilingSchema.validate(df, lazy=True)
        assert len(validated) == 1

    def test_required_fields_missing_fails(self):
        df = pd.DataFrame([{
            "cik": None,
            "company_name": None,
            "tickers": None,
            "sic": None,
            "industry": None,
            "filing_date": None,
            "period_of_report": None,
            "revenue": None,
            "net_income": None,
            "risk_factors": None,
            "business_description": None,
            "legal_proceedings": None,
            "legal_case_count": 0,
        }])
        with pytest.raises(SchemaErrors):
            SECFilingSchema.validate(df, lazy=True)

    def test_negative_net_income_passes(self):
        df = pd.DataFrame([{
            "cik": 1000045,
            "company_name": "Test Corp",
            "tickers": None,
            "sic": None,
            "industry": None,
            "filing_date": "2026-02-28",
            "period_of_report": None,
            "revenue": None,
            "net_income": -500000.0,
            "risk_factors": None,
            "business_description": None,
            "legal_proceedings": None,
            "legal_case_count": 0,
        }])
        validated = SECFilingSchema.validate(df, lazy=True)
        assert len(validated) == 1

    def test_negative_legal_case_count_fails(self):
        df = pd.DataFrame([{
            "cik": 1000045,
            "company_name": "Test Corp",
            "tickers": None,
            "sic": None,
            "industry": None,
            "filing_date": "2026-02-28",
            "period_of_report": None,
            "revenue": None,
            "net_income": None,
            "risk_factors": None,
            "business_description": None,
            "legal_proceedings": None,
            "legal_case_count": -1,
        }])
        with pytest.raises(SchemaErrors):
            SECFilingSchema.validate(df, lazy=True)


class TestGoogleArticleSchema:
    def test_valid_dataframe_passes(self):
        df = pd.DataFrame([{
            "title": "Lockheed Wins Contract",
            "source": "Reuters",
            "published": "2026-07-22T10:00:00Z",
            "link": "https://reuters.com/article-1",
            "snippet": "Lockheed Martin won a contract...",
        }])
        validated = GoogleArticleSchema.validate(df, lazy=True)
        assert len(validated) == 1

    def test_title_required_fails(self):
        df = pd.DataFrame([{
            "title": None,
            "source": "Reuters",
            "published": None,
            "link": None,
            "snippet": None,
        }])
        with pytest.raises(SchemaErrors):
            GoogleArticleSchema.validate(df, lazy=True)

    def test_empty_article_list_passes(self):
        df = pd.DataFrame({c: pd.Series(dtype=object) for c in [
            "title", "source", "published", "link", "snippet",
        ]})
        validated = GoogleArticleSchema.validate(df, lazy=True)
        assert len(validated) == 0
```

- [ ] **Step 5: Run tests to verify schemas work**

Run: `pytest tests/test_quality.py -v`
Expected: All tests pass

- [ ] **Step 6: Commit**

```bash
git add requirements.txt pyproject.toml src/quality/__init__.py src/quality/schemas.py tests/test_quality.py
git commit -m "feat: add Pandera schemas for collector data validation"
```

---

### Task 2: Create QualityReport dataclass and check() implementation

**Files:**
- Create: `src/quality/report.py`
- Modify: `tests/test_quality.py`

**Interfaces:**
- Consumes: `USAwardSchema`, `SECFilingSchema`, `GoogleArticleSchema` from `src.quality.schemas`; `SourceData` from `src.models`
- Produces: `QualityReport` dataclass, `check(results: dict[str, SourceData]) -> dict[str, QualityReport]`

- [ ] **Step 1: Create `src/quality/report.py`**

```python
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import pandas as pd
from pandera.errors import SchemaErrors

from src.models import SourceData
from src.quality.schemas import (
    GoogleArticleSchema,
    SECFilingSchema,
    USAwardSchema,
)


@dataclass
class QualityReport:
    source_name: str
    company: str
    collected_at: datetime
    passed: bool
    errors: list[dict] = field(default_factory=list)
    completeness: float = 1.0
    row_count: int = 0
    freshness_days: float | None = None


def _flatten_usa_spending(raw: dict) -> pd.DataFrame:
    awards = raw.get("awards", [])
    rows = []
    for award in awards:
        rows.append({
            "award_id": award.get("Award ID"),
            "recipient_name": award.get("Recipient Name"),
            "funding_agency": award.get("Funding Agency"),
            "awarding_agency": award.get("Awarding Agency"),
            "total_obligation": award.get("Total Obligation"),
            "naics_code": str(award.get("naics_code", "")) if award.get("naics_code") else None,
            "end_date": award.get("Period of Performance Current End Date"),
        })
    return pd.DataFrame(rows)


def _flatten_sec_filing(raw: dict, summary: dict | None = None) -> pd.DataFrame:
    summary = summary or {}
    return pd.DataFrame([{
        "cik": raw.get("cik"),
        "company_name": raw.get("company_name"),
        "tickers": raw.get("tickers"),
        "sic": raw.get("sic"),
        "industry": raw.get("industry"),
        "filing_date": raw.get("filing_date"),
        "period_of_report": raw.get("period_of_report"),
        "revenue": summary.get("revenue"),
        "net_income": summary.get("net_income"),
        "risk_factors": raw.get("risk_factors"),
        "business_description": raw.get("business_description"),
        "legal_proceedings": raw.get("legal_proceedings"),
        "legal_case_count": summary.get("legal_case_count"),
    }])


def _flatten_google_news(raw: dict) -> pd.DataFrame:
    entries = raw.get("entries", [])
    rows = []
    for entry in entries:
        rows.append({
            "title": entry.get("title"),
            "source": entry.get("source", {}).get("title")
            if isinstance(entry.get("source"), dict)
            else entry.get("source"),
            "published": entry.get("published"),
            "link": entry.get("link"),
            "snippet": entry.get("summary"),
        })
    return pd.DataFrame(rows)


_SCHEMA_MAP = {
    "USAspending": (USAwardSchema, lambda raw, **kw: _flatten_usa_spending(raw)),
    "SEC EDGAR": (SECFilingSchema, lambda raw, **kw: _flatten_sec_filing(raw, kw.get("summary"))),
    "Google News": (GoogleArticleSchema, lambda raw, **kw: _flatten_google_news(raw)),
}


def _parse_date(date_str: str | None) -> datetime | None:
    if not date_str:
        return None
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%SZ"):
        try:
            return datetime.strptime(date_str[:19], fmt)
        except (ValueError, IndexError):
            continue
    return None


def _compute_freshness(raw: dict, source_name: str) -> float | None:
    if source_name == "USAspending":
        awards = raw.get("awards", [])
        dates = [
            a.get("Period of Performance Current End Date")
            for a in awards if a.get("Period of Performance Current End Date")
        ]
        if not dates:
            return None
        parsed = [_parse_date(d) for d in dates]
        parsed = [d for d in parsed if d]
        if not parsed:
            return None
        max_date = max(parsed)
    elif source_name == "SEC EDGAR":
        raw_date = raw.get("filing_date")
        parsed = _parse_date(raw_date)
        if not parsed:
            return None
        max_date = parsed
    elif source_name == "Google News":
        entries = raw.get("entries", [])
        dates = [e.get("published") for e in entries if e.get("published")]
        if not dates:
            return None
        parsed = [_parse_date(d) for d in dates]
        parsed = [d for d in parsed if d]
        if not parsed:
            return None
        max_date = max(parsed)
    else:
        return None
    return (datetime.now(timezone.utc) - max_date).days


def _compute_completeness(df: pd.DataFrame, schema) -> float:
    expected = set(schema.__fields__)
    if df.empty:
        return 0.0
    present = df.notna().sum().sum()
    total = len(expected) * len(df)
    return present / total if total > 0 else 1.0


def check(results: dict[str, SourceData]) -> dict[str, QualityReport]:
    reports = {}
    for collector_name, source_data in results.items():
        source_name = source_data.source_name
        raw = source_data.raw

        if source_data.error or not raw:
            reports[collector_name] = QualityReport(
                source_name=source_name,
                company=source_data.company,
                collected_at=source_data.collected_at,
                passed=False,
                errors=[],
                completeness=0.0,
                row_count=0,
                freshness_days=None,
            )
            continue

        schema_info = _SCHEMA_MAP.get(source_name)
        if schema_info is None:
            reports[collector_name] = QualityReport(
                source_name=source_name,
                company=source_data.company,
                collected_at=source_data.collected_at,
                passed=False,
                errors=[{"field": "_source", "check": "schema_registered", "value": source_name, "error": f"No schema registered for source: {source_name}"}],
                completeness=0.0,
                row_count=0,
                freshness_days=None,
            )
            continue

        schema, flattener = schema_info
        df = flattener(raw, summary=source_data.summary)

        all_errors = []
        try:
            schema.validate(df, lazy=True)
        except SchemaErrors as exc:
            for err in exc.schema_errors:
                all_errors.append({
                    "field": err.schema.name or str(err.schema),
                    "check": err.check,
                    "value": str(err.data) if hasattr(err, "data") else None,
                    "error": str(err.message),
                })

        if source_name == "Google News" and len(df) > 1:
            titles = df["title"].dropna()
            if titles.duplicated().any():
                dupes = titles[titles.duplicated()].unique()
                all_errors.append({
                    "field": "title",
                    "check": "no_duplicates",
                    "value": str(list(dupes)),
                    "error": f"Duplicate article titles found: {list(dupes)}",
                })

        passed = len(all_errors) == 0
        completeness = _compute_completeness(df, schema)
        row_count = len(df)
        freshness_days = _compute_freshness(raw, source_name)

        reports[collector_name] = QualityReport(
            source_name=source_name,
            company=source_data.company,
            collected_at=source_data.collected_at,
            passed=passed,
            errors=all_errors,
            completeness=completeness,
            row_count=row_count,
            freshness_days=freshness_days,
        )

    return reports
```

- [ ] **Step 2: Add report tests to `tests/test_quality.py`**

Append to `tests/test_quality.py`:

```python
from datetime import datetime, timezone

from src.models import SourceData
from src.quality.report import QualityReport, check, _compute_completeness, _compute_freshness


class TestQualityReport:
    def test_passed_no_errors(self):
        report = QualityReport(
            source_name="Test",
            company="Test Corp",
            collected_at=datetime.now(timezone.utc),
            passed=True,
            errors=[],
            completeness=1.0,
            row_count=5,
            freshness_days=10.0,
        )
        assert report.passed
        assert len(report.errors) == 0
        assert report.completeness == 1.0

    def test_passed_false_with_errors(self):
        report = QualityReport(
            source_name="Test",
            company="Test Corp",
            collected_at=datetime.now(timezone.utc),
            passed=False,
            errors=[{"field": "title", "check": "not_nullable", "value": None, "error": "column 'title' failed not_nullable"}],
            completeness=0.5,
            row_count=1,
            freshness_days=None,
        )
        assert not report.passed
        assert len(report.errors) == 1


class TestCheckIntegration:
    def test_check_usa_spending_valid(self):
        results = {
            "USAspendingCollector": SourceData(
                source_name="USAspending",
                company="Lockheed Martin",
                collected_at=datetime.now(timezone.utc),
                raw={
                    "recipient": {"name": "LOCKHEED MARTIN CORPORATION"},
                    "awards": [
                        {
                            "Award ID": "FA1234",
                            "Recipient Name": "LOCKHEED MARTIN CORPORATION",
                            "Funding Agency": "Department of Defense",
                            "Awarding Agency": "Air Force",
                            "Total Obligation": 5000000.0,
                            "naics_code": 336411,
                            "Period of Performance Current End Date": "2027-06-30",
                        }
                    ],
                },
                summary={},
            )
        }
        reports = check(results)
        assert "USAspendingCollector" in reports
        report = reports["USAspendingCollector"]
        assert report.passed
        assert report.row_count == 1
        assert report.completeness == 1.0

    def test_check_sec_edgar_valid(self):
        results = {
            "SECEdgarCollector": SourceData(
                source_name="SEC EDGAR",
                company="NICOLETA BRANDS INC",
                collected_at=datetime.now(timezone.utc),
                raw={
                    "cik": 1000045,
                    "company_name": "NICOLETA BRANDS INC",
                    "tickers": None,
                    "sic": None,
                    "industry": None,
                    "filing_date": "2026-02-28",
                    "period_of_report": "2025-12-31",
                    "revenue": None,
                    "net_income": None,
                    "risk_factors": None,
                    "business_description": None,
                    "legal_proceedings": None,
                    "legal_case_count": 0,
                },
                summary={},
            )
        }
        reports = check(results)
        assert "SECEdgarCollector" in reports
        report = reports["SECEdgarCollector"]
        assert report.passed

    def test_check_google_news_valid(self):
        results = {
            "GoogleNewsCollector": SourceData(
                source_name="Google News",
                company="Lockheed Martin",
                collected_at=datetime.now(timezone.utc),
                raw={
                    "entries": [
                        {
                            "title": "Lockheed Wins Contract",
                            "source": {"title": "Reuters"},
                            "published": "2026-07-22T10:00:00Z",
                            "link": "https://reuters.com/article-1",
                            "summary": "Lockheed Martin won...",
                        }
                    ]
                },
                summary={},
            )
        }
        reports = check(results)
        assert "GoogleNewsCollector" in reports
        report = reports["GoogleNewsCollector"]
        assert report.passed

    def test_check_google_news_duplicate_titles(self):
        results = {
            "GoogleNewsCollector": SourceData(
                source_name="Google News",
                company="Lockheed Martin",
                collected_at=datetime.now(timezone.utc),
                raw={
                    "entries": [
                        {
                            "title": "Same Headline",
                            "source": {"title": "Reuters"},
                            "published": "2026-07-22T10:00:00Z",
                            "link": "https://reuters.com/article-1",
                            "summary": "First article",
                        },
                        {
                            "title": "Same Headline",
                            "source": {"title": "Bloomberg"},
                            "published": "2026-07-22T11:00:00Z",
                            "link": "https://bloomberg.com/article-2",
                            "summary": "Second article",
                        },
                    ]
                },
                summary={},
            )
        }
        reports = check(results)
        report = reports["GoogleNewsCollector"]
        assert not report.passed
        assert any("duplicate" in e["check"] for e in report.errors)

    def test_check_handles_collector_error(self):
        results = {
            "SECEdgarCollector": SourceData(
                source_name="SEC EDGAR",
                company="Unknown Corp",
                collected_at=datetime.now(timezone.utc),
                raw={},
                summary={},
                error="Company not found",
            )
        }
        reports = check(results)
        report = reports["SECEdgarCollector"]
        assert not report.passed
        assert report.completeness == 0.0

    def test_check_handles_empty_raw(self):
        results = {
            "USAspendingCollector": SourceData(
                source_name="USAspending",
                company="Test Corp",
                collected_at=datetime.now(timezone.utc),
                raw={},
                summary={},
            )
        }
        reports = check(results)
        report = reports["USAspendingCollector"]
        assert report.row_count == 0
        assert report.completeness == 0.0

    def test_google_news_empty_entries_passes(self):
        results = {
            "GoogleNewsCollector": SourceData(
                source_name="Google News",
                company="Test Corp",
                collected_at=datetime.now(timezone.utc),
                raw={"entries": []},
                summary={},
            )
        }
        reports = check(results)
        report = reports["GoogleNewsCollector"]
        assert report.passed
        assert report.row_count == 0


class TestCompleteness:
    def test_full_completeness(self):
        df = pd.DataFrame([{"a": 1, "b": "x", "c": 3.0}])

        class FakeSchema:
            __fields__ = {"a": ..., "b": ..., "c": ...}

        assert _compute_completeness(df, FakeSchema) == 1.0

    def test_partial_completeness(self):
        df = pd.DataFrame([{"a": 1, "b": None, "c": 3.0}])

        class FakeSchema:
            __fields__ = {"a": ..., "b": ..., "c": ...}

        assert _compute_completeness(df, FakeSchema) == 2 / 3
```

- [ ] **Step 3: Run tests**

Run: `pytest tests/test_quality.py -v`
Expected: All tests pass

- [ ] **Step 4: Commit**

```bash
git add src/quality/report.py tests/test_quality.py
git commit -m "feat: add QualityReport dataclass and check() implementation"
```

---

### Task 3: Integrate with collect.py and pipeline

**Files:**
- Modify: `collect.py`
- Modify: `src/pipeline.py`
- Modify: `notebooks/phase1.ipynb`

**Interfaces:**
- Consumes: `check()` from `src.quality`, `run_pipeline()` from `src.pipeline`
- Produces: CLI output with quality report, optional validate flag, notebook cell

- [ ] **Step 1: Update `collect.py` to print quality report**

Edit `collect.py`:

```python
import argparse
import json

from src.pipeline import run_pipeline
from src.quality import check


def main():
    parser = argparse.ArgumentParser(description="Supplier Risk Scorecard — Data Collection")
    parser.add_argument("company", help="Supplier company name")
    args = parser.parse_args()

    data = run_pipeline(args.company)
    print(json.dumps(data, indent=2, default=str))

    print("\n" + "=" * 60)
    print("DATA QUALITY REPORT")
    print("=" * 60)
    reports = check(data["sources"])
    for collector_name, report in reports.items():
        status = "PASS" if report.passed else "FAIL"
        print(f"\n{collector_name} [{status}]")
        print(f"  Source:       {report.source_name}")
        print(f"  Company:      {report.company}")
        print(f"  Collected:    {report.collected_at}")
        print(f"  Rows:         {report.row_count}")
        print(f"  Completeness: {report.completeness:.1%}")
        print(f"  Freshness:    {report.freshness_days} days" if report.freshness_days is not None else "  Freshness:    N/A")
        if report.errors:
            print(f"  Errors ({len(report.errors)}):")
            for err in report.errors:
                print(f"    - {err['field']}: {err['error']}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Add optional validate flag to `pipeline.py`**

Edit `src/pipeline.py`:

```python
from src.collectors.usa_spending import USAspendingCollector
from src.collectors.sec_edgar import SECEdgarCollector
from src.collectors.google_news import GoogleNewsCollector
from src.quality import check


def run_pipeline(company: str, validate: bool = False) -> dict:
    results = {}
    for collector_cls in [USAspendingCollector, SECEdgarCollector, GoogleNewsCollector]:
        collector = collector_cls(company)
        results[collector_cls.__name__] = collector.collect()
    output = {"company": company, "sources": results}
    if validate:
        output["quality"] = check(results)
    return output
```

- [ ] **Step 3: Add quality check cell to notebook**

Append a new cell to `notebooks/phase1.ipynb`:

```json
{
 "cell_type": "code",
 "execution_count": null,
 "metadata": {},
 "outputs": [],
 "source": [
  "from src.quality import check\n",
  "\n",
  "reports = check(data[\"sources\"])\n",
  "for name, r in reports.items():\n",
  "    status = \"PASS\" if r.passed else \"FAIL\"\n",
  "    print(f\"{name:25s} [{status}]  rows={r.row_count}  completeness={r.completeness:.0%}  freshness={r.freshness_days or 'N/A'}d\")\n",
  "    if r.errors:\n",
  "        for err in r.errors:\n",
  "            print(f\"  {'':25s}  {err['field']}: {err['error']}\")"
 ]
}
```

- [ ] **Step 4: Run existing tests to verify nothing broken**

Run: `pytest tests/ -v`
Expected: All tests pass

- [ ] **Step 5: Commit**

```bash
git add collect.py src/pipeline.py notebooks/phase1.ipynb
git commit -m "feat: integrate data quality checks into pipeline, CLI, and notebook"
```
