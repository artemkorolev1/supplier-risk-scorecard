from datetime import datetime, timezone

from pygooglenews import GoogleNews

from src.collectors.base import BaseCollector
from src.models import SourceData


class GoogleNewsCollector(BaseCollector):
    @staticmethod
    def _source_name() -> str:
        return "Google News"

    def _collect(self) -> SourceData:
        gn = GoogleNews()
        response = gn.search(self.company)
        entries = response.get("entries", [])[:20]

        summary = {
            "article_count": len(entries),
            "articles": [
                {
                    "title": e.get("title"),
                    "source": e.get("source", {}).get("title")
                    if isinstance(e.get("source"), dict)
                    else e.get("source"),
                    "published": e.get("published"),
                    "link": e.get("link"),
                    "snippet": e.get("summary"),
                }
                for e in entries
            ],
        }

        return SourceData(
            source_name=self._source_name(),
            company=self.company,
            collected_at=datetime.now(timezone.utc),
            raw={"entries": entries},
            summary=summary,
        )
