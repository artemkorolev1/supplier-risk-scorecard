from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional


@dataclass
class SourceData:
    source_name: str
    company: str
    collected_at: datetime
    raw: dict
    summary: dict
    error: Optional[str] = None
    bronze_path: Path | None = None
    silver_path: Path | None = None
