# Data Persistence & Quality Refinement — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Save scraped data to a bronze/silver medallion folder hierarchy with notebook file links, and refine completeness metrics using pandera-native mechanisms.

**Architecture:** `run_pipeline()` gets an `output_dir` parameter and auto-saves raw JSON to `data/{source}/bronze/` and validated DataFrames to `data/{source}/silver/` — each `SourceData` carries its file paths. The quality check splits completeness (required fields) from coverage (optional fields) using `SchemaErrors.failure_cases`, and reports per-field statistics.

**Tech Stack:** Python 3.10+, pandera 0.32, pandas, requests

## Global Constraints

- All new methods need tests before implementation (TDD)
- `data/` is gitignored — never commit scraped files
- Company slug: spaces → underscores, lowercase, no special chars
- File naming: `{CollectorClassName}_{CompanySlug}_{YYYY-MM-DD}.json`
- Bronze = `SourceData.raw` verbatim; Silver = validated DataFrame via `df.to_json(orient="records")`

---

### Task 1: Update USAwardSchema — make key fields required

**Files:**
- Modify: `src/quality/schemas.py`
- Modify: `tests/test_quality.py`

**Interfaces:**
- Consumes: existing `USAwardSchema` definition
- Produces: updated `USAwardSchema` where `award_id`, `recipient_name`, `total_obligation` are required

- [ ] **Step 1: Write failing tests**

Replace `test_nullable_fields_accept_none` since `award_id`, `recipient_name`, `total_obligation` will no longer accept nulls.

Add to `tests/test_quality.py` in `TestUSAwardSchema`:

```python
def test_required_fields_reject_none(self):
    df = pd.DataFrame({
        "award_id": [None],
        "recipient_name": ["Test Corp"],
        "funding_agency": ["DOD"],
        "awarding_agency": ["Navy"],
        "total_obligation": [500000.0],
        "naics_code": ["336411"],
        "end_date": ["2026-12-31"],
    })
    with pytest.raises(SchemaErrors):
        USAwardSchema.validate(df, lazy=True)

def test_optional_fields_still_accept_none(self):
    df = pd.DataFrame({
        "award_id": ["ABC-123"],
        "recipient_name": ["Test Corp"],
        "funding_agency": [None],
        "awarding_agency": [None],
        "total_obligation": [500000.0],
        "naics_code": [None],
        "end_date": [None],
    })
    validated = USAwardSchema.validate(df, lazy=True)
    assert len(validated) == 1
```

Remove the old `test_nullable_fields_accept_none` test entirely.

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_quality.py::TestUSAwardSchema -v`
Expected: new tests fail with SchemaErrors for not_nullable check

- [ ] **Step 3: Update schema**

In `src/quality/schemas.py`, remove `nullable=True` from `award_id`, `recipient_name`, `total_obligation`:

```python
class USAwardSchema(DataFrameModel):
    award_id: str = Field()
    recipient_name: str = Field()
    funding_agency: str = Field(nullable=True)
    awarding_agency: str = Field(nullable=True)
    total_obligation: float = Field(ge=0)
    naics_code: str = Field(nullable=True)
    end_date: str = Field(nullable=True)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_quality.py::TestUSAwardSchema -v`
Expected: all 4 tests pass (valid, negative_obligation, empty_list, required_fields_reject_none, optional_fields_still_accept_none)

- [ ] **Step 5: Commit**

```bash
git add src/quality/schemas.py tests/test_quality.py
git commit -m "feat: make award_id, recipient_name, total_obligation required in USAwardSchema"
```

---

### Task 2: Split completeness/coverage + add per-field stats in QualityReport

**Files:**
- Modify: `src/quality/report.py`
- Modify: `tests/test_quality.py`

**Interfaces:**
- Consumes: `QualityReport` (add `coverage` and `fields` fields), `_compute_completeness()` (new signature)
- Produces: `check()` returns reports with `completeness` (required only), `coverage` (optional), `fields` (per-field stats)

- [ ] **Step 1: Write failing tests for the new metric behavior**

Replace `TestCompleteness` class in `tests/test_quality.py`:

The new `_compute_completeness` takes a `DataFrameSchema` (not `FakeSchema` with `__fields__`), so tests need real schemas.

```python
class TestCompletenessAndCoverage:
    def test_full_required_all_present(self):
        df = pd.DataFrame([{
            "award_id": "ABC-123",
            "recipient_name": "Test Corp",
            "funding_agency": None,
            "awarding_agency": None,
            "total_obligation": 500000.0,
            "naics_code": None,
            "end_date": None,
        }])
        completeness, coverage = _compute_completeness(df, USAwardSchema.to_schema())
        assert completeness == 1.0
        # 3 required fields (award_id, recipient_name, total_obligation) all present → 1.0

    def test_partial_required_missing(self):
        df = pd.DataFrame([{
            "award_id": "ABC-123",
            "recipient_name": None,
            "funding_agency": None,
            "awarding_agency": None,
            "total_obligation": 500000.0,
            "naics_code": None,
            "end_date": None,
        }])
        completeness, coverage = _compute_completeness(df, USAwardSchema.to_schema())
        assert completeness == 2 / 3

    def test_coverage_optional_fields(self):
        df = pd.DataFrame([{
            "award_id": "ABC-123",
            "recipient_name": "Test Corp",
            "funding_agency": "DOD",
            "awarding_agency": None,
            "total_obligation": 500000.0,
            "naics_code": "336411",
            "end_date": None,
        }])
        completeness, coverage = _compute_completeness(df, USAwardSchema.to_schema())
        assert completeness == 1.0
        # 4 optional fields (funding_agency, awarding_agency, naics_code, end_date): 2 non-null → 0.5
        assert coverage == 0.5

    def test_empty_dataframe(self):
        df = pd.DataFrame({c: pd.Series(dtype=object) for c in [
            "award_id", "recipient_name", "funding_agency", "awarding_agency",
            "total_obligation", "naics_code", "end_date",
        ]})
        df["total_obligation"] = df["total_obligation"].astype(float)
        completeness, coverage = _compute_completeness(df, USAwardSchema.to_schema())
        assert completeness == 0.0
        assert coverage == 0.0
```

Update `TestCheckIntegration.test_check_usa_spending_valid` to check `coverage`:

```python
assert report.completeness == 1.0
assert report.coverage == pytest.approx(0.857, rel=0.01)  # 6/7 non-null optional cells
assert "fields" in report.__dict__
assert "award_id" in report.fields
```

Update the `QualityReport` constructors in `TestQualityReport` to include `coverage` and `fields`:

```python
def test_passed_no_errors(self):
    report = QualityReport(
        source_name="Test",
        company="Test Corp",
        collected_at=datetime.now(timezone.utc),
        passed=True,
        errors=[],
        completeness=1.0,
        coverage=1.0,
        row_count=5,
        freshness_days=10.0,
        fields={},
    )
    assert report.passed
    assert report.coverage == 1.0
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_quality.py -v`
Expected: TestCompletenessAndCoverage fails (function signature mismatch), TestCheckIntegration fails (coverage missing), TestQualityReport fails (coverage missing)

- [ ] **Step 3: Update QualityReport dataclass**

In `src/quality/report.py`:

```python
@dataclass
class QualityReport:
    source_name: str
    company: str
    collected_at: datetime
    passed: bool
    errors: list[dict] = field(default_factory=list)
    completeness: float = 1.0
    coverage: float = 1.0
    row_count: int = 0
    freshness_days: float | None = None
    fields: dict[str, dict] = field(default_factory=dict)
```

- [ ] **Step 4: Rewrite _compute_completeness**

Replace the existing `_compute_completeness` with the pandera-native version:

```python
def _compute_completeness(df: pd.DataFrame, schema) -> tuple[float, float]:
    from pandera.errors import SchemaErrors

    required_cols = {name for name, col in schema.columns.items() if not col.nullable}
    optional_cols = {name for name, col in schema.columns.items() if col.nullable}

    try:
        schema.validate(df, lazy=True)
        completeness = 1.0 if required_cols else 1.0
    except SchemaErrors as err:
        failures = err.failure_cases
        if not required_cols:
            completeness = 1.0
        else:
            nulls_in_required = failures[
                (failures["schema_context"] == "Column")
                & (failures["check"] == "not_nullable")
                & (failures["column"].isin(required_cols))
            ]
            required_cells = len(required_cols) * max(len(df), 1)
            completeness = 1.0 - len(nulls_in_required) / required_cells

    if not optional_cols or df.empty:
        coverage = 1.0
    else:
        present = df[list(optional_cols)].notna().sum().sum()
        total = len(optional_cols) * len(df)
        coverage = present / total

    return max(0.0, completeness), min(coverage, 1.0)
```

- [ ] **Step 5: Add _compute_field_stats helper**

```python
def _compute_field_stats(df: pd.DataFrame, schema) -> dict[str, dict]:
    import numpy as np

    fields = {}
    for name, col_info in schema.columns.items():
        series = df[name] if name in df.columns else pd.Series(dtype=object)
        nulls = int(series.isna().sum())
        total = len(df)

        entry = {
            "required": not col_info.nullable,
            "dtype": str(series.dtype) if not series.empty else str(col_info.dtype),
            "nulls": f"{nulls}/{total}",
            "unique": int(series.nunique()) if series.dtype in ("object", "string") and total > 0 else None,
        }

        if pd.api.types.is_numeric_dtype(series) and total > 0 and nulls < total:
            entry["stats"] = {
                "min": float(series.min()) if not pd.isna(series.min()) else None,
                "max": float(series.max()) if not pd.isna(series.max()) else None,
                "mean": float(series.mean()) if not pd.isna(series.mean()) else None,
            }
        elif series.dtype == "object" and total > 0 and nulls < total:
            samples = series.dropna().unique()[:3].tolist()
            entry["samples"] = [str(s) for s in samples]

        fields[name] = entry

    return fields
```

- [ ] **Step 6: Update `check()` to use new functions**

In the `check()` function, after computing `completeness`:

```python
completeness, coverage = _compute_completeness(df, schema)
fields = _compute_field_stats(df, schema)
```

And in the `QualityReport` constructor:

```python
reports[collector_name] = QualityReport(
    source_name=source_name,
    company=source_data.company,
    collected_at=source_data.collected_at,
    passed=passed,
    errors=all_errors,
    completeness=completeness,
    coverage=coverage,
    row_count=row_count,
    freshness_days=freshness_days,
    fields=fields,
)
```

The error-path and empty-raw-path QualityReport constructors should also include `coverage=0.0` and `fields={}`.

- [ ] **Step 7: Run tests to verify they pass**

Run: `pytest tests/test_quality.py -v`
Expected: all tests pass

- [ ] **Step 8: Commit**

```bash
git add src/quality/report.py tests/test_quality.py
git commit -m "feat: split completeness/coverage metrics, add per-field stats using pandera failure_cases"
```

---

### Task 3: Add bronze_path and silver_path to SourceData

**Files:**
- Modify: `src/models.py`
- Modify: `tests/test_usa_spending.py`
- Modify: `tests/test_sec_edgar.py`
- Modify: `tests/test_google_news.py`

**Interfaces:**
- Consumes: existing `SourceData` dataclass
- Produces: `SourceData` with `bronze_path: Path | None = None` and `silver_path: Path | None = None`

- [ ] **Step 1: Write failing tests**

In `tests/test_usa_spending.py`, add to `TestUSAspendingCollector`:

```python
def test_bronze_silver_paths_default_to_none(self):
    collector = USAspendingCollector("Acme Corp")
    result = collector.collect()
    assert result.bronze_path is None
    assert result.silver_path is None
```

Similar test in `tests/test_sec_edgar.py` and `tests/test_google_news.py`.

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_usa_spending.py::TestUSAspendingCollector::test_bronze_silver_paths_default_to_none -v`
Expected: AttributeError (bronze_path not on SourceData)

- [ ] **Step 3: Update SourceData**

In `src/models.py`:

```python
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional


@dataclass
class SourceData:
    source_name: str
    company: str
    collected_at: datetime
    raw: dict
    summary: dict
    error: Optional[str] = None
    bronze_path: Path | None = None
    silver_path: Path | None = None
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_usa_spending.py tests/test_sec_edgar.py tests/test_google_news.py -v`
Expected: all pass

- [ ] **Step 5: Commit**

```bash
git add src/models.py tests/test_usa_spending.py tests/test_sec_edgar.py tests/test_google_news.py
git commit -m "feat: add bronze_path and silver_path fields to SourceData"
```

---

### Task 4: Pipeline save logic — bronze/silver persistence

**Files:**
- Create: `tests/test_pipeline.py`
- Modify: `src/pipeline.py`

**Interfaces:**
- Consumes: `run_pipeline(company, output_dir="data", validate=False)` new signature, `SourceData` with path fields
- Produces: saved JSON files in `data/{source}/bronze/` and `data/{source}/silver/`; `SourceData` with paths set

- [ ] **Step 1: Write failing tests**

Create `tests/test_pipeline.py`:

```python
import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from src.models import SourceData
from src.pipeline import run_pipeline


def _slug(company: str) -> str:
    return company.replace(" ", "_").lower()


class TestPipelineFilePersistence:
    def test_saves_bronze_json(self, tmp_path):
        data = run_pipeline("Test Corp", output_dir=str(tmp_path))
        for name, source in data["sources"].items():
            bronze = source.bronze_path
            assert bronze is not None
            assert bronze.exists()
            with open(bronze) as f:
                saved = json.load(f)
            assert saved == source.raw

    def test_saves_silver_json_when_validating(self, tmp_path):
        data = run_pipeline("Test Corp", output_dir=str(tmp_path), validate=True)
        for name, source in data["sources"].items():
            silver = source.silver_path
            assert silver is not None
            assert silver.exists()

    def test_file_naming_convention(self, tmp_path):
        data = run_pipeline("Test Corp", output_dir=str(tmp_path))
        for name, source in data["sources"].items():
            bronze = source.bronze_path
            assert name in bronze.name
            assert _slug("Test Corp") in bronze.name
            assert bronze.suffix == ".json"
            parent = bronze.parent
            assert parent.name == "bronze"
            assert parent.parent.name == source.source_name.replace(" ", "_")

    def test_does_not_save_silver_without_validate(self, tmp_path):
        data = run_pipeline("Test Corp", output_dir=str(tmp_path), validate=False)
        for name, source in data["sources"].items():
            assert source.silver_path is None

    def test_returns_paths_in_data(self, tmp_path):
        data = run_pipeline("Test Corp", output_dir=str(tmp_path))
        for name, source in data["sources"].items():
            assert source.bronze_path is not None
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_pipeline.py -v`
Expected: all fail (run_pipeline doesn't accept output_dir yet)

- [ ] **Step 3: Add helper functions to pipeline.py**

Add to `src/pipeline.py`:

```python
import json
from datetime import datetime, timezone
from pathlib import Path


def _slug(company: str) -> str:
    return company.replace(" ", "_")


def _ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def _save_bronze(source_data: SourceData, output_dir: Path, collector_cls_name: str) -> Path:
    output_dir = output_dir.resolve()
    slug = _slug(source_data.company)
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    source_dir = source_data.source_name.replace(" ", "_")
    filename = f"{collector_cls_name}_{slug}_{date_str}.json"
    path = _ensure_dir(output_dir / source_dir / "bronze") / filename
    with open(path, "w") as f:
        json.dump(source_data.raw, f, indent=2, default=str)
    return path


def _save_silver(df, source_data: SourceData, output_dir: Path, collector_cls_name: str) -> Path:
    output_dir = output_dir.resolve()
    slug = _slug(source_data.company)
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    source_dir = source_data.source_name.replace(" ", "_")
    filename = f"{collector_cls_name}_{slug}_{date_str}.json"
    path = _ensure_dir(output_dir / source_dir / "silver") / filename
    import pandas as pd
    df.to_json(path, orient="records", indent=2)
    return path
```

- [ ] **Step 4: Update run_pipeline**

```python
def run_pipeline(company: str, output_dir: str | Path = "data", validate: bool = False) -> dict:
    output_dir = Path(output_dir)
    results = {}
    for collector_cls in [USAspendingCollector, SECEdgarCollector, GoogleNewsCollector]:
        collector = collector_cls(company)
        source_data = collector.collect()
        source_data.bronze_path = _save_bronze(source_data, output_dir, collector_cls.__name__)
        results[collector_cls.__name__] = source_data

    output = {"company": company, "sources": results}

    if validate:
        from src.quality import check
        quality_reports = check(results)
        for collector_name, source_data in results.items():
            report = quality_reports[collector_name]
            if report.passed:
                from src.quality.report import _flatten_usa_spending, _flatten_sec_filing, _flatten_google_news
                from src.quality.schemas import USAwardSchema, SECFilingSchema, GoogleArticleSchema
                flat_map = {
                    "USAspending": (_flatten_usa_spending, USAwardSchema),
                    "SEC EDGAR": (_flatten_sec_filing, SECFilingSchema),
                    "Google News": (_flatten_google_news, GoogleArticleSchema),
                }
                flattener, schema_cls = flat_map.get(source_data.source_name, (None, None))
                if flattener and report.passed:
                    df = flattener(source_data.raw, summary=source_data.summary)
                    source_data.silver_path = _save_silver(df, source_data, output_dir, collector_name)
        output["quality"] = quality_reports

    return output
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest tests/test_pipeline.py -v`
Expected: all pass

- [ ] **Step 6: Commit**

```bash
git add src/pipeline.py tests/test_pipeline.py
git commit -m "feat: save bronze/silver files from run_pipeline with medallion folder layout"
```

---

### Task 5: CLI output shows file paths

**Files:**
- Modify: `collect.py`

- [ ] **Step 1: Update main() to print file paths**

```python
def main():
    parser = argparse.ArgumentParser(description="Supplier Risk Scorecard — Data Collection")
    parser.add_argument("company", help="Supplier company name")
    parser.add_argument("--output-dir", default="data", help="Output directory (default: data)")
    parser.add_argument("--validate", action="store_true", help="Run schema validation")
    args = parser.parse_args()

    data = run_pipeline(args.company, output_dir=args.output_dir, validate=args.validate)

    print("\n" + "=" * 60)
    print("SAVED FILES")
    print("=" * 60)
    for collector_name, source in data["sources"].items():
        if source.bronze_path:
            print(f"  Bronze: {source.bronze_path}")
        if source.silver_path:
            print(f"  Silver: {source.silver_path}")

    print("\n" + "=" * 60)
    print("DATA QUALITY REPORT")
    print("=" * 60)
    if "quality" in data:
        reports = data["quality"]
    else:
        from src.quality import check
        reports = check(data["sources"])

    for collector_name, report in reports.items():
        status = "PASS" if report.passed else "FAIL"
        print(f"\n{collector_name} [{status}]")
        print(f"  Source:       {report.source_name}")
        print(f"  Company:      {report.company}")
        print(f"  Collected:    {report.collected_at}")
        print(f"  Rows:         {report.row_count}")
        print(f"  Completeness: {report.completeness:.1%}")
        print(f"  Coverage:     {report.coverage:.1%}")
        print(f"  Freshness:    {report.freshness_days} days" if report.freshness_days is not None else "  Freshness:    N/A")
        if report.errors:
            print(f"  Errors ({len(report.errors)}):")
            for err in report.errors:
                print(f"    - {err['field']}: {err['error']}")
```

- [ ] **Step 2: Verify output**

Run: `python collect.py "Test Corp" --validate`
Expected: shows SAVED FILES section with bronze paths, quality report with completeness + coverage

- [ ] **Step 3: Commit**

```bash
git add collect.py
git commit -m "feat: show bronze/silver file paths and coverage metric in CLI output"
```

---

### Task 6: Notebook updates — file links + per-field stats

**Files:**
- Modify: `notebooks/phase1.ipynb`

**Note:** Since `.ipynb` is JSON, show code blocks for the cell source content rather than the full cell JSON. The implementer edits the `.ipynb` file directly.

- [ ] **Step 1: Add a new cell after the pipeline run that shows file links**

After the `data = run_pipeline("Lockheed Martin")` cell:

```python
from pathlib import Path

project_root = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()

print("=" * 60)
print("SAVED FILES")
print("=" * 60)
for name, src in data["sources"].items():
    if src.bronze_path:
        abs_path = project_root / src.bronze_path
        print(f"{name:25s}  Bronze: [open]({abs_path.as_uri()})")
    if src.silver_path:
        abs_path = project_root / src.silver_path
        print(f"{name:25s}  Silver: [open]({abs_path.as_uri()})")
```

- [ ] **Step 2: Replace the per-collector summary cells with a unified per-field stats display**

Replace cells 4-6 (the per-collector pprint cells) with a single cell:

```python
from pprint import pprint

for name, src in data["sources"].items():
    print(f"\n{'=' * 60}")
    print(f"{src.source_name} — {src.company} — Collected: {src.collected_at}")
    print(f"{'=' * 60}")
    if src.error:
        print(f"  ERROR: {src.error}")
        continue

    print(f"  Contract count: {src.summary.get('contract_count', 'N/A')}")
    print(f"  Total obligations: ${src.summary.get('total_obligations', 0):,.2f}")
    print(f"  Active contracts: {src.summary.get('active_count', 'N/A')}")
    print(f"  Unique agencies: {src.summary.get('unique_agency_count', 'N/A')}")
```

- [ ] **Step 3: Replace the quality check cell with stats + links display**

```python
from src.quality import check

reports = check(data["sources"])

for name, r in reports.items():
    status = "PASS" if r.passed else "FAIL"
    print(f"\n{'─' * 60}")
    print(f"{name:30s} [{status}]")
    print(f"{'─' * 60}")
    print(f"  completeness={r.completeness:.0%}  coverage={r.coverage:.0%}  freshness={r.freshness_days}d" if r.freshness_days else f"  completeness={r.completeness:.0%}  coverage={r.coverage:.0%}  freshness=N/A")

    src = data["sources"][name]
    if src.bronze_path:
        print(f"  Bronze: [📄]({src.bronze_path.resolve().as_uri()})")
    if src.silver_path:
        print(f"  Silver: [📄]({src.silver_path.resolve().as_uri()})")

    if r.fields:
        print(f"\n  {'Field':25s} {'Req':5s} {'Nulls':8s} {'Unique':8s} {'Stats/Samples'}")
        print(f"  {'─'*25} {'─':5s} {'─':8s} {'─':8s} {'─'*30}")
        for field_name, info in r.fields.items():
            req = "yes" if info["required"] else "no"
            nulls = info["nulls"]
            unique = str(info["unique"]) if info["unique"] is not None else "—"
            if info.get("stats"):
                stats = f"{info['stats']['min']:,.0f} – {info['stats']['max']:,.0f}"
            elif info.get("samples"):
                stats = ", ".join(str(s) for s in info["samples"][:3])
            else:
                stats = "—"
            print(f"  {field_name:25s} {req:5s} {nulls:8s} {unique:8s} {stats}")

    if r.errors:
        print(f"\n  Errors ({len(r.errors)}):")
        for err in r.errors:
            print(f"    - {err['field']}: {err['error']}")
```

- [ ] **Step 4: Commit**

```bash
git add notebooks/phase1.ipynb
git commit -m "feat: show file links and per-field stats in notebook"
```
