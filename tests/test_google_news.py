from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest

from src.collectors.google_news import GoogleNewsCollector
from src.models import SourceData


@pytest.fixture
def collector():
    return GoogleNewsCollector("Acme Corp")


MOCK_ENTRIES = [
    {
        "title": "Acme Corp Earnings Beat Estimates",
        "source": {"title": "Financial Times"},
        "published": "Mon, 15 Jul 2024 14:30:00 GMT",
        "link": "https://example.com/acme-earnings",
        "summary": "Acme Corp reported strong quarterly results.",
    },
    {
        "title": "Acme Corp Announces New CEO",
        "source": {"title": "Reuters"},
        "published": "Tue, 16 Jul 2024 09:00:00 GMT",
        "link": "https://example.com/acme-ceo",
        "summary": "Acme Corp appointed a new chief executive.",
    },
]


class TestGoogleNewsCollector:
    def test_successful_collection(self, collector):
        mock_gn = MagicMock()
        mock_gn.search.return_value = {"entries": MOCK_ENTRIES}

        with patch("src.collectors.google_news.GoogleNews", return_value=mock_gn):
            result = collector.collect()

        assert isinstance(result, SourceData)
        assert result.source_name == "Google News"
        assert result.company == "Acme Corp"
        assert isinstance(result.collected_at, datetime)
        assert result.collected_at.tzinfo is not None
        assert result.error is None

        assert result.summary["article_count"] == 2
        assert len(result.summary["articles"]) == 2

        article = result.summary["articles"][0]
        assert article["title"] == "Acme Corp Earnings Beat Estimates"
        assert article["source"] == "Financial Times"
        assert article["published"] == "Mon, 15 Jul 2024 14:30:00 GMT"
        assert article["link"] == "https://example.com/acme-earnings"
        assert article["snippet"] == "Acme Corp reported strong quarterly results."

        assert result.raw["entries"] == MOCK_ENTRIES

    def test_limits_to_20_articles(self, collector):
        many_entries = [{"title": f"Article {i}"} for i in range(30)]
        mock_gn = MagicMock()
        mock_gn.search.return_value = {"entries": many_entries}

        with patch("src.collectors.google_news.GoogleNews", return_value=mock_gn):
            result = collector.collect()

        assert result.summary["article_count"] == 20
        assert len(result.summary["articles"]) == 20

    def test_error_handling_on_feed_failure(self, collector):
        mock_gn = MagicMock()
        mock_gn.search.side_effect = RuntimeError("Network error")

        with patch("src.collectors.google_news.GoogleNews", return_value=mock_gn):
            result = collector.collect()

        assert isinstance(result, SourceData)
        assert result.source_name == "Google News"
        assert result.company == "Acme Corp"
        assert result.error == "Network error"
        assert result.summary == {}

    def test_empty_results(self, collector):
        mock_gn = MagicMock()
        mock_gn.search.return_value = {"entries": []}

        with patch("src.collectors.google_news.GoogleNews", return_value=mock_gn):
            result = collector.collect()

        assert result.error is None
        assert result.summary["article_count"] == 0
        assert result.summary["articles"] == []

    def test_bronze_silver_paths_default_to_none(self, collector):
        mock_gn = MagicMock()
        mock_gn.search.return_value = {"entries": []}

        with patch("src.collectors.google_news.GoogleNews", return_value=mock_gn):
            result = collector.collect()

        assert result.bronze_path is None
        assert result.silver_path is None

    def test_source_field_as_string(self, collector):
        entries = [
            {
                "title": "Article",
                "source": "Direct Source String",
                "published": "Mon, 15 Jul 2024 00:00:00 GMT",
                "link": "https://example.com",
            }
        ]
        mock_gn = MagicMock()
        mock_gn.search.return_value = {"entries": entries}

        with patch("src.collectors.google_news.GoogleNews", return_value=mock_gn):
            result = collector.collect()

        assert result.summary["articles"][0]["source"] == "Direct Source String"
