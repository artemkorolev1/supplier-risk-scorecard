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
