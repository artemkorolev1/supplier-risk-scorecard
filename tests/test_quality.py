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
            coverage=1.0,
            row_count=5,
            freshness_days=10.0,
            fields={},
        )
        assert report.passed
        assert len(report.errors) == 0
        assert report.completeness == 1.0
        assert report.coverage == 1.0

    def test_passed_false_with_errors(self):
        report = QualityReport(
            source_name="Test",
            company="Test Corp",
            collected_at=datetime.now(timezone.utc),
            passed=False,
            errors=[{"field": "title", "check": "not_nullable", "value": None, "error": "column 'title' failed not_nullable"}],
            completeness=0.5,
            coverage=0.5,
            row_count=1,
            freshness_days=None,
            fields={},
        )
        assert not report.passed
        assert len(report.errors) == 1
        assert report.coverage == 0.5
        assert report.fields == {}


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
        assert report.coverage == 1.0
        assert "fields" in report.__dict__
        assert "award_id" in report.fields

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
                    "risk_factors": None,
                    "business_description": None,
                    "legal_proceedings": None,
                },
                summary={"revenue": None, "net_income": None, "legal_case_count": 0},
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
        assert completeness == pytest.approx(2 / 3)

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
