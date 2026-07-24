from datetime import datetime, timezone

import requests

from src.collectors.base import BaseCollector
from src.models import SourceData

USA_SPENDING_BASE = "https://api.usaspending.gov/api/v2"
REQUEST_TIMEOUT = 30


class USAspendingCollector(BaseCollector):
    def __init__(self, company: str):
        super().__init__(company)
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})

    @staticmethod
    def _source_name() -> str:
        return "USAspending"

    def _collect(self) -> SourceData:
        recipient_info = self._find_recipient()
        awards = self._fetch_awards()
        summary = self._compute_summary(awards)
        return SourceData(
            source_name=self._source_name(),
            company=self.company,
            collected_at=datetime.now(timezone.utc),
            raw={"recipient": recipient_info, "awards": awards},
            summary=summary,
        )

    def _find_recipient(self) -> dict:
        url = f"{USA_SPENDING_BASE}/autocomplete/recipient/"
        resp = self.session.post(
            url, json={"search_text": self.company}, timeout=REQUEST_TIMEOUT
        )
        resp.raise_for_status()
        results = resp.json().get("results", [])
        return results[0] if results else {}

    def _fetch_awards(self) -> list:
        url = f"{USA_SPENDING_BASE}/search/spending_by_award/"
        payload = {
            "filters": {
                "recipient_search_text": [self.company],
                "award_type_codes": ["A", "B", "C", "D"],
            },
            "fields": [
                "Award ID",
                "Recipient Name",
                "Funding Agency",
                "Awarding Agency",
                "Total Obligation",
                "naics_code",
                "Period of Performance Current End Date",
            ],
            "limit": 100,
            "sort": "Award ID",
        }
        resp = self.session.post(url, json=payload, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        return resp.json().get("results", [])

    @staticmethod
    def _compute_summary(awards: list) -> dict:
        total_obligations = 0.0
        active_count = 0
        completed_count = 0
        agencies = set()
        naics_codes = set()

        now = datetime.now()

        for award in awards:
            obligations = award.get("Total Obligation")
            if obligations is not None:
                total_obligations += obligations

            end_date_str = award.get("Period of Performance Current End Date")
            if end_date_str:
                try:
                    end_date = datetime.strptime(end_date_str[:10], "%Y-%m-%d")
                    if end_date >= now:
                        active_count += 1
                    else:
                        completed_count += 1
                except (ValueError, TypeError):
                    completed_count += 1

            agency = award.get("Funding Agency")
            if agency:
                agencies.add(agency)

            naics = award.get("naics_code")
            if naics:
                naics_codes.add(str(naics))

        return {
            "total_obligations": total_obligations,
            "contract_count": len(awards),
            "active_count": active_count,
            "completed_count": completed_count,
            "unique_agencies": sorted(agencies),
            "unique_agency_count": len(agencies),
            "unique_naics_codes": sorted(naics_codes),
            "unique_naics_count": len(naics_codes),
        }
