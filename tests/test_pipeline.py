import json
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import pytest

from src.models import SourceData
from src.pipeline import run_pipeline


def _slug(company: str) -> str:
    return company.replace(" ", "_").lower()


@pytest.fixture(autouse=True)
def mock_collectors():
    now = datetime.now(timezone.utc)

    usa_raw = {
        "recipient": {"name": "TEST CORPORATION", "duns": "123456789"},
        "awards": [
            {
                "Award ID": "FA1234",
                "Recipient Name": "TEST CORPORATION",
                "Funding Agency": "Department of Defense",
                "Awarding Agency": "Air Force",
                "Total Obligation": 5000000.0,
                "naics_code": 336411,
                "Period of Performance Current End Date": "2027-06-30",
            }
        ],
    }

    sec_raw = {
        "cik": 1000045,
        "company_name": "TEST CORPORATION",
        "tickers": None,
        "sic": None,
        "industry": None,
        "filing_date": "2025-12-31",
        "period_of_report": "2025-12-31",
        "risk_factors": None,
        "business_description": None,
        "legal_proceedings": None,
    }

    google_raw = {
        "entries": [
            {
                "title": "Test Corp Wins Contract",
                "source": {"title": "Reuters"},
                "published": "2026-07-22T10:00:00Z",
                "link": "https://reuters.com/article-1",
                "summary": "Test Corp won a contract.",
            }
        ]
    }

    usa = SourceData(source_name="USAspending", company="Test Corp", collected_at=now, raw=usa_raw, summary={"total_obligations": 5000000.0, "contract_count": 1, "active_count": 1, "completed_count": 0, "unique_agency_count": 1, "unique_naics_count": 1})

    sec = SourceData(source_name="SEC EDGAR", company="Test Corp", collected_at=now, raw=sec_raw, summary={"revenue": None, "net_income": None, "legal_case_count": 0})

    google = SourceData(source_name="Google News", company="Test Corp", collected_at=now, raw=google_raw, summary={})

    classes = {}
    for cls_name, data in [("USAspendingCollector", usa), ("SECEdgarCollector", sec), ("GoogleNewsCollector", google)]:
        cls = type(cls_name, (), {"__init__": lambda self, company: None, "collect": lambda self, d=data: d})
        classes[cls_name] = cls

    with patch("src.pipeline.USAspendingCollector", classes["USAspendingCollector"]), \
         patch("src.pipeline.SECEdgarCollector", classes["SECEdgarCollector"]), \
         patch("src.pipeline.GoogleNewsCollector", classes["GoogleNewsCollector"]):
        yield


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
