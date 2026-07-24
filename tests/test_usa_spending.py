from unittest.mock import MagicMock, patch

import pytest

from src.collectors.usa_spending import USAspendingCollector
from src.models import SourceData


@pytest.fixture
def mock_session():
    with patch("src.collectors.usa_spending.requests.Session") as cls:
        session = MagicMock()
        cls.return_value = session
        yield session


def _mock_response(json_data, status_code=200):
    resp = MagicMock()
    resp.json.return_value = json_data
    resp.status_code = status_code
    if status_code >= 400:
        resp.raise_for_status.side_effect = Exception(f"HTTP {status_code}")
    else:
        resp.raise_for_status.return_value = None
    return resp


class TestUSAspendingCollector:
    def test_successful_collection(self, mock_session):
        mock_session.post.side_effect = [
            _mock_response({
                "results": [{"id": 42, "name": "Acme Corp", "duns": "123456789"}]
            }),
            _mock_response({
                "results": [
                    {
                        "Total Obligation": 100000.0,
                        "Period of Performance Current End Date": "2030-01-01",
                        "Funding Agency": "Dept of Defense",
                        "naics_code": "541330",
                    },
                    {
                        "Total Obligation": 50000.0,
                        "Period of Performance Current End Date": "2020-06-15",
                        "Funding Agency": "NASA",
                        "naics_code": "541715",
                    },
                ]
            }),
        ]

        collector = USAspendingCollector("Acme Corp")
        result = collector.collect()

        assert isinstance(result, SourceData)
        assert result.source_name == "USAspending"
        assert result.company == "Acme Corp"
        assert result.error is None

        assert result.summary["total_obligations"] == 150000.0
        assert result.summary["contract_count"] == 2
        assert result.summary["active_count"] == 1
        assert result.summary["completed_count"] == 1
        assert result.summary["unique_agency_count"] == 2
        assert result.summary["unique_naics_count"] == 2

    def test_collection_without_recipient_match(self, mock_session):
        mock_session.post.side_effect = [
            _mock_response({"results": []}),
            _mock_response({"results": []}),
        ]

        collector = USAspendingCollector("Unknown Corp")
        result = collector.collect()

        assert result.error is None
        assert result.summary["contract_count"] == 0
        assert result.summary["total_obligations"] == 0.0
        assert result.raw["recipient"] == {}

    def test_error_handling(self, mock_session):
        mock_session.post.side_effect = ConnectionError("Network failure")

        collector = USAspendingCollector("Acme Corp")
        result = collector.collect()

        assert result.source_name == "USAspending"
        assert result.error is not None
        assert "Network failure" in result.error
        assert result.raw == {}

    def test_bronze_silver_paths_default_to_none(self, mock_session):
        mock_session.post.side_effect = [
            _mock_response({
                "results": [{"id": 42, "name": "Acme Corp", "duns": "123456789"}]
            }),
            _mock_response({"results": []}),
        ]

        collector = USAspendingCollector("Acme Corp")
        result = collector.collect()
        assert result.bronze_path is None
        assert result.silver_path is None

    def test_summary_with_no_awards(self, mock_session):
        mock_session.post.side_effect = [
            _mock_response({"results": [{"id": 1, "name": "Co", "duns": "1"}]}),
            _mock_response({"results": []}),
        ]

        collector = USAspendingCollector("Co")
        result = collector.collect()

        assert result.error is None
        assert result.summary["contract_count"] == 0
        assert result.summary["total_obligations"] == 0.0
        assert result.summary["active_count"] == 0
        assert result.summary["completed_count"] == 0
