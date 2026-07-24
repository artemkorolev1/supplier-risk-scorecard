from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import pytest

from src.models import SourceData
from src.quality.report import QualityReport


@pytest.fixture
def mock_pipeline_data():
    now = datetime.now(timezone.utc)
    sources = {
        "USAspendingCollector": SourceData(
            source_name="USAspending",
            company="Test Corp",
            collected_at=now,
            raw={"awards": []},
            summary={},
            bronze_path=Path("/fake/bronze/USAspending_Test_Corp_2026-07-24.json"),
            silver_path=Path("/fake/silver/USAspending_Test_Corp_2026-07-24.json"),
        ),
        "SECEdgarCollector": SourceData(
            source_name="SEC EDGAR",
            company="Test Corp",
            collected_at=now,
            raw={"cik": 123},
            summary={},
            bronze_path=Path("/fake/bronze/SECEdgar_Test_Corp_2026-07-24.json"),
            silver_path=Path("/fake/silver/SECEdgar_Test_Corp_2026-07-24.json"),
        ),
        "GoogleNewsCollector": SourceData(
            source_name="Google News",
            company="Test Corp",
            collected_at=now,
            raw={"entries": []},
            summary={},
            bronze_path=Path("/fake/bronze/GoogleNews_Test_Corp_2026-07-24.json"),
        ),
    }
    return {"company": "Test Corp", "sources": sources}


@pytest.fixture
def mock_quality_reports():
    now = datetime.now(timezone.utc)
    return {
        "USAspendingCollector": QualityReport(
            source_name="USAspending",
            company="Test Corp",
            collected_at=now,
            passed=True,
            completeness=1.0,
            coverage=0.85,
            row_count=5,
            freshness_days=10.0,
        ),
        "SECEdgarCollector": QualityReport(
            source_name="SEC EDGAR",
            company="Test Corp",
            collected_at=now,
            passed=True,
            completeness=0.95,
            coverage=0.75,
            row_count=1,
            freshness_days=30.0,
        ),
        "GoogleNewsCollector": QualityReport(
            source_name="Google News",
            company="Test Corp",
            collected_at=now,
            passed=True,
            completeness=0.8,
            coverage=0.6,
            row_count=3,
            freshness_days=2.0,
        ),
    }


class TestCollectCliFlags:
    def test_passes_output_dir_to_pipeline(self):
        from collect import main

        test_args = ["collect.py", "Test Corp", "--output-dir", "/tmp/test_out"]
        with patch("sys.argv", test_args), \
             patch("collect.run_pipeline") as mock_pipeline, \
             patch("sys.stdout", StringIO()):
            main()

        mock_pipeline.assert_called_once()
        _, kwargs = mock_pipeline.call_args
        assert kwargs.get("output_dir") == "/tmp/test_out"

    def test_passes_validate_flag_to_pipeline(self):
        from collect import main

        test_args = ["collect.py", "Test Corp", "--validate"]
        with patch("sys.argv", test_args), \
             patch("collect.run_pipeline") as mock_pipeline, \
             patch("sys.stdout", StringIO()):
            main()

        mock_pipeline.assert_called_once()
        _, kwargs = mock_pipeline.call_args
        assert kwargs.get("validate") is True

    def test_output_dir_default_is_data(self):
        from collect import main

        test_args = ["collect.py", "Test Corp"]
        with patch("sys.argv", test_args), \
             patch("collect.run_pipeline") as mock_pipeline, \
             patch("sys.stdout", StringIO()):
            main()

        mock_pipeline.assert_called_once()
        _, kwargs = mock_pipeline.call_args
        assert kwargs.get("output_dir") == "data"

    def test_validate_default_is_false(self):
        from collect import main

        test_args = ["collect.py", "Test Corp"]
        with patch("sys.argv", test_args), \
             patch("collect.run_pipeline") as mock_pipeline, \
             patch("sys.stdout", StringIO()):
            main()

        mock_pipeline.assert_called_once()
        _, kwargs = mock_pipeline.call_args
        assert kwargs.get("validate") is False


class TestCollectOutput:
    def test_saved_files_section_shows_bronze_paths(self, mock_pipeline_data):
        from collect import main

        test_args = ["collect.py", "Test Corp"]
        out = StringIO()
        with patch("sys.argv", test_args), \
             patch("collect.run_pipeline", return_value=mock_pipeline_data), \
             patch("src.quality.check", return_value={}), \
             patch("sys.stdout", out):
            main()

        output = out.getvalue()
        assert "SAVED FILES" in output
        assert "Bronze: /fake/bronze/USAspending_Test_Corp_2026-07-24.json" in output
        assert "Bronze: /fake/bronze/SECEdgar_Test_Corp_2026-07-24.json" in output
        assert "Bronze: /fake/bronze/GoogleNews_Test_Corp_2026-07-24.json" in output

    def test_saved_files_section_shows_silver_paths(self, mock_pipeline_data):
        from collect import main

        test_args = ["collect.py", "Test Corp"]
        out = StringIO()
        with patch("sys.argv", test_args), \
             patch("collect.run_pipeline", return_value=mock_pipeline_data), \
             patch("src.quality.check", return_value={}), \
             patch("sys.stdout", out):
            main()

        output = out.getvalue()
        assert "Silver: /fake/silver/USAspending_Test_Corp_2026-07-24.json" in output
        assert "Silver: /fake/silver/SECEdgar_Test_Corp_2026-07-24.json" in output

    def test_quality_report_includes_coverage(self, mock_pipeline_data, mock_quality_reports):
        from collect import main

        test_args = ["collect.py", "Test Corp"]
        out = StringIO()
        with patch("sys.argv", test_args), \
             patch("collect.run_pipeline", return_value=mock_pipeline_data), \
             patch("src.quality.check", return_value=mock_quality_reports), \
             patch("sys.stdout", out):
            main()

        output = out.getvalue()
        assert "Coverage:" in output
        assert "85.0%" in output or "85.0 %" in output

    def test_uses_quality_from_pipeline_when_present(self, mock_pipeline_data, mock_quality_reports):
        from collect import main

        mock_pipeline_data["quality"] = mock_quality_reports
        test_args = ["collect.py", "Test Corp"]
        out = StringIO()
        with patch("sys.argv", test_args), \
             patch("collect.run_pipeline", return_value=mock_pipeline_data), \
             patch("sys.stdout", out):
            main()

        output = out.getvalue()
        assert "Coverage:" in output
