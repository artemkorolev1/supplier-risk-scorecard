from unittest.mock import MagicMock, patch

import pytest

from src.collectors.sec_edgar import SECEdgarCollector
from src.models import SourceData


class TestSECEdgarCollector:
    def test_successful_collection(self):
        mock_tenk = MagicMock()
        mock_tenk.filing_date = "2024-10-31"
        mock_tenk.period_of_report = "2024-09-28"
        mock_tenk.risk_factors = "Item 1A. Risk Factors. The company faces risks."
        mock_tenk.business = "Item 1. Business. We design and manufacture."
        mock_tenk.items = ["Item 1", "Item 1A", "Item 3", "Item 4"]

        mock_financials = MagicMock()
        mock_financials.get_revenue.return_value = 400000000000.0
        mock_financials.get_net_income.return_value = 100000000000.0
        mock_tenk.financials = mock_financials

        mock_item3 = MagicMock()
        mock_item3.text.return_value = (
            "Item 3. Legal Proceedings. "
            "We are involved in Smith v. Corp and Jones vs. Inc."
        )
        mock_tenk.sections.get.return_value = mock_item3

        mock_company = MagicMock()
        mock_company.cik = 320193
        mock_company.name = "Apple Inc."
        mock_company.tickers = ["AAPL"]
        mock_company.sic = "3571"
        mock_company.industry = "ELECTRONIC COMPUTERS"
        mock_company.latest_tenk = mock_tenk

        mock_results = MagicMock()
        mock_results.__len__.return_value = 1
        mock_results.__getitem__.return_value = mock_company

        collector = SECEdgarCollector("Apple")

        with patch("src.collectors.sec_edgar.set_identity"), \
             patch("src.collectors.sec_edgar.find", return_value=mock_results):
            result = collector.collect()

        assert isinstance(result, SourceData)
        assert result.source_name == "SEC EDGAR"
        assert result.company == "Apple"
        assert result.error is None
        assert result.summary["revenue"] == 400000000000.0
        assert result.summary["net_income"] == 100000000000.0
        assert result.summary["filing_date"] == "2024-10-31"
        assert result.summary["legal_case_count"] == 2
        assert "Risk Factors" in result.summary["risk_factors_excerpt"]
        assert "Business" in result.summary["business_description_excerpt"]
        assert result.raw["cik"] == 320193
        assert result.raw["company_name"] == "Apple Inc."

    def test_company_not_found(self):
        collector = SECEdgarCollector("UnknownCorp")

        with patch("src.collectors.sec_edgar.set_identity"), \
             patch("src.collectors.sec_edgar.find", return_value=None):
            result = collector.collect()

        assert isinstance(result, SourceData)
        assert result.error is not None
        assert "not found" in result.error.lower()

    def test_no_tenk_filing(self):
        mock_company = MagicMock()
        mock_company.latest_tenk = None

        mock_results = MagicMock()
        mock_results.__len__.return_value = 1
        mock_results.__getitem__.return_value = mock_company

        collector = SECEdgarCollector("Apple")

        with patch("src.collectors.sec_edgar.set_identity"), \
             patch("src.collectors.sec_edgar.find", return_value=mock_results):
            result = collector.collect()

        assert isinstance(result, SourceData)
        assert result.error is not None
        assert "10-K" in result.error

    def test_unexpected_error_handled(self):
        collector = SECEdgarCollector("Apple")

        with patch("src.collectors.sec_edgar.set_identity"), \
             patch("src.collectors.sec_edgar.find", side_effect=RuntimeError("SEC timeout")):
            result = collector.collect()

        assert isinstance(result, SourceData)
        assert result.error is not None
        assert "SEC timeout" in result.error

    def test_partial_financials(self):
        mock_tenk = MagicMock()
        mock_tenk.filing_date = "2024-10-31"
        mock_tenk.period_of_report = "2024-09-28"
        mock_tenk.risk_factors = "Item 1A. Risk Factors."
        mock_tenk.business = "Item 1. Business."

        mock_financials = MagicMock()
        mock_financials.get_revenue.return_value = 400000000000.0
        mock_financials.get_net_income.side_effect = Exception("Net income not available")
        mock_tenk.financials = mock_financials

        mock_tenk.sections.get.return_value = None
        mock_tenk.items = ["Item 1", "Item 1A"]

        mock_company = MagicMock()
        mock_company.cik = 320193
        mock_company.name = "Apple Inc."
        mock_company.tickers = ["AAPL"]
        mock_company.latest_tenk = mock_tenk

        mock_results = MagicMock()
        mock_results.__len__.return_value = 1
        mock_results.__getitem__.return_value = mock_company

        collector = SECEdgarCollector("Apple")

        with patch("src.collectors.sec_edgar.set_identity"), \
             patch("src.collectors.sec_edgar.find", return_value=mock_results):
            result = collector.collect()

        assert isinstance(result, SourceData)
        assert result.error is None
        assert result.summary["revenue"] == 400000000000.0
        assert result.summary["net_income"] is None

    def test_bronze_silver_paths_default_to_none(self):
        mock_tenk = MagicMock()
        mock_tenk.filing_date = "2024-10-31"
        mock_tenk.period_of_report = "2024-09-28"
        mock_tenk.risk_factors = "Item 1A. Risk Factors."
        mock_tenk.business = "Item 1. Business."

        mock_financials = MagicMock()
        mock_financials.get_revenue.return_value = 400000000000.0
        mock_financials.get_net_income.return_value = 100000000000.0
        mock_tenk.financials = mock_financials

        mock_tenk.sections.get.return_value = None
        mock_tenk.items = ["Item 1", "Item 1A"]

        mock_company = MagicMock()
        mock_company.cik = 320193
        mock_company.name = "Apple Inc."
        mock_company.tickers = ["AAPL"]
        mock_company.latest_tenk = mock_tenk

        mock_results = MagicMock()
        mock_results.__len__.return_value = 1
        mock_results.__getitem__.return_value = mock_company

        collector = SECEdgarCollector("Apple")

        with patch("src.collectors.sec_edgar.set_identity"), \
             patch("src.collectors.sec_edgar.find", return_value=mock_results):
            result = collector.collect()

        assert result.bronze_path is None
        assert result.silver_path is None

    def test_no_legal_proceedings(self):
        mock_tenk = MagicMock()
        mock_tenk.filing_date = "2024-10-31"
        mock_tenk.period_of_report = "2024-09-28"
        mock_tenk.risk_factors = "Risk factors."
        mock_tenk.business = "Business."

        mock_financials = MagicMock()
        mock_financials.get_revenue.return_value = 1000000.0
        mock_financials.get_net_income.return_value = 500000.0
        mock_tenk.financials = mock_financials

        mock_tenk.sections.get.return_value = None

        mock_company = MagicMock()
        mock_company.cik = 12345
        mock_company.name = "Test Inc."
        mock_company.tickers = ["TST"]
        mock_company.latest_tenk = mock_tenk

        mock_results = MagicMock()
        mock_results.__len__.return_value = 1
        mock_results.__getitem__.return_value = mock_company

        collector = SECEdgarCollector("Test")

        with patch("src.collectors.sec_edgar.set_identity"), \
             patch("src.collectors.sec_edgar.find", return_value=mock_results):
            result = collector.collect()

        assert isinstance(result, SourceData)
        assert result.error is None
        assert result.summary["legal_case_count"] == 0
