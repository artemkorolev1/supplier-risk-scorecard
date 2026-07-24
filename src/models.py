from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class SourceData:
    source_name: str
    company: str
    collected_at: datetime
    raw: dict
    summary: dict
    error: Optional[str] = None
