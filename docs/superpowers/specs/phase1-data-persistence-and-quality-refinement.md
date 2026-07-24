# Phase 1 — Data Persistence & Quality Refinement

## Motivation

The notebook currently prints inline summaries per collector but doesn't save
the scraped data to disk. The quality report computes a flat completeness
metric that treats required and optional fields identically, making it
impossible to distinguish "missing required data" from "optional data just
wasn't available".

Two changes:
1. **Bronze/silver/gold medallion layout** in `data/` — each collector's data
   is persisted to an organized folder hierarchy, and the notebook shows
   clickable file links + per-field statistics instead of bare summaries.
2. **Pandera-native quality metrics** — completeness measures required fields
   only; coverage measures optional fields; per-field stats printed inline.

---

## 1. Data Folder Layout

```
data/
├── USAspending/
│   ├── bronze/
│   │   └── USAspendingCollector_{Company}_{Date}.json
│   └── silver/
│       └── USAspendingCollector_{Company}_{Date}.json
├── SEC_EDGAR/
│   ├── bronze/
│   │   └── SECEdgarCollector_{Company}_{Date}.json
│   └── silver/
│       └── SECEdgarCollector_{Company}_{Date}.json
└── Google_News/
    ├── bronze/
    │   └── GoogleNewsCollector_{Company}_{Date}.json
    └── silver/
        └── GoogleNewsCollector_{Company}_{Date}.json
```

- **bronze** = raw API response verbatim (`SourceData.raw`), JSON
- **silver** = validated/flattened DataFrame, JSON (via `df.to_json`)
- **gold** = reserved for future aggregated scorecard output

No subdirectories per company — company name is embedded in the filename.

### File naming

```
{CollectorClassName}_{CompanySlug}_{YYYY-MM-DD}.json
```

- `CollectorClassName` = the Python class name (e.g. `USAspendingCollector`)
- `CompanySlug` = company name, spaces → underscores, no special chars
- `Date` = ISO 8601 date of collection

---

## 2. Pipeline Changes

### `SourceData` model (`src/models.py`)

Add two optional path fields:

```python
from pathlib import Path

@dataclass
class SourceData:
    # ... existing fields ...
    bronze_path: Path | None = None
    silver_path: Path | None = None
```

### `run_pipeline()` (`src/pipeline.py`)

```python
def run_pipeline(
    company: str,
    output_dir: str | Path = "data",
    validate: bool = False,
) -> dict:
```

After each collector runs:
1. Serialize `source_data.raw` to JSON → `{output_dir}/{source}/bronze/{filename}`
2. If `validate=True`: flatten, validate, serialize DataFrame → `{output_dir}/{source}/silver/{filename}`
3. Set `source_data.bronze_path` / `source_data.silver_path`
4. Return paths alongside existing data

### `collect.py`

After `run_pipeline()`, print a summary that includes file paths:

```
Wrote data/USAspending/bronze/USAspendingCollector_Lockheed_Martin_2025-07-23.json
Wrote data/USAspending/silver/USAspendingCollector_Lockheed_Martin_2025-07-23.json
...
```

---

## 3. Quality Report (Pandera-native)

### Schema adjustments

Make these fields required in the schemas (remove `nullable=True`):

| Schema | Required fields |
|--------|----------------|
| `USAwardSchema` | `award_id`, `recipient_name`, `total_obligation` |
| `SECFilingSchema` | no change (cik, company_name, filing_date, legal_case_count) |
| `GoogleArticleSchema` | no change (title) |

### Metric split

- **completeness** = non-null cells in required fields ÷ total required cells
  Uses `SchemaErrors.failure_cases` — finds rows where
  `schema_context == "Column"` and `check == "not_nullable"` and
  `column in required_cols`. Missing rows = completeness gap.
- **coverage** = non-null cells in optional fields ÷ total optional cells
  Simple `df.notna()` count on nullable columns.

Both returned from `_compute_completeness()` as a `(completeness, coverage)` tuple.

### `QualityReport` changes

```python
@dataclass
class QualityReport:
    # ... existing fields ...
    completeness: float = 1.0    # required fields only
    coverage: float = 1.0        # new — optional fields
```

### Per-field statistics

The `check()` function also computes per-field stats using `df.describe(include='all')`:

| Stat | Source |
|------|--------|
| Null count / total rows | `df.isna().sum()` / `len(df)` |
| Unique values (strings) | `df[col].nunique()` |
| Min / Max (numeric) | `df[col].min()` / `df[col].max()` |
| Sample values (strings) | `df[col].dropna().unique()[:3]` |

These are returned in a new field:

```python
@dataclass
class QualityReport:
    # ...
    fields: dict[str, dict] = field(default_factory=dict)
    # e.g. {"award_id": {"nulls": "0/42", "unique": 42, ...}, ...}
```

---

## 4. Notebook Output Layout

For each collector, the notebook shows:

```
USAspendingCollector  [PASS]  completeness=100%  coverage=72%
  📄 bronze | 📄 silver

  Field              Req   Nulls   Unique  Stats
  ─────────────────────────────────────────────────
  award_id           yes   0/42    42      —
  recipient_name     yes   0/42    1       Lockheed Martin
  funding_agency     no    12/42   5       DoD, NASA, DOE...
  total_obligation   yes   0/42    —       $1K – $100M
  naics_code         no    8/42    3       336411, 541330...
  end_date           no    3/42    —       2024-01 – 2030-06
```

Links use Jupyter-compatible `file://` URIs pointing to the absolute path of
the bronze/silver file.

---

## 5. Non-goals

- No `gold` stage yet (future scorecard aggregation)
- No HTML report file on disk — report is rendered inline in the notebook
- No changes to how collectors fetch data — only how results are saved and reported

---

## 6. Files changed

| File | Change |
|------|--------|
| `src/models.py` | Add `bronze_path`, `silver_path` to `SourceData` |
| `src/pipeline.py` | Add `output_dir` param, save bronze/silver, return paths |
| `src/quality/schemas.py` | Mark `award_id`, `recipient_name`, `total_obligation` as required |
| `src/quality/report.py` | Split completeness/coverage, add per-field stats, use `failure_cases` |
| `collect.py` | Print file paths after pipeline |
| `notebooks/phase1.ipynb` | Show file links + per-field stats instead of bare summaries |
