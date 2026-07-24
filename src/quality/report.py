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
    df = pd.DataFrame(rows)
    for col in ("title", "source", "published", "link", "snippet"):
        if col not in df.columns:
            df[col] = pd.Series(dtype=object)
    return df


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
            return datetime.strptime(date_str[:19], fmt).replace(tzinfo=timezone.utc)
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
                "error": str(err),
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
