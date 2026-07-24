import logging
from abc import ABC, abstractmethod
from datetime import datetime, timezone

from src.models import SourceData

logger = logging.getLogger(__name__)


class BaseCollector(ABC):
    def __init__(self, company: str):
        self.company = company

    def collect(self) -> SourceData:
        try:
            return self._collect()
        except Exception as exc:
            logger.warning("%s failed for %s: %s", type(self).__name__, self.company, exc)
            return SourceData(
                source_name=self._source_name(),
                company=self.company,
                collected_at=datetime.now(timezone.utc),
                raw={},
                summary={},
                error=str(exc),
            )

    @abstractmethod
    def _collect(self) -> SourceData:
        ...

    @staticmethod
    @abstractmethod
    def _source_name() -> str:
        ...
