import json
from datetime import datetime, timezone
from pathlib import Path

from src.collectors.usa_spending import USAspendingCollector
from src.collectors.sec_edgar import SECEdgarCollector
from src.collectors.google_news import GoogleNewsCollector
from src.models import SourceData
from src.quality import check


def _slug(company: str) -> str:
    return company.replace(" ", "_").lower()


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


def run_pipeline(company: str, output_dir: str | Path = "data", validate: bool = False) -> dict:
    output_dir = Path(output_dir)
    results = {}
    for collector_cls in [USAspendingCollector, SECEdgarCollector, GoogleNewsCollector]:
        collector = collector_cls(company)
        source_data = collector.collect()
        source_data.raw = json.loads(json.dumps(source_data.raw, default=str))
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
                    kwargs = {}
                    if source_data.source_name == "SEC EDGAR":
                        kwargs["summary"] = source_data.summary
                    df = flattener(source_data.raw, **kwargs)
                    source_data.silver_path = _save_silver(df, source_data, output_dir, collector_name)
        output["quality"] = quality_reports

    return output
