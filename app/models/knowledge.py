from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(slots=True)
class KnowledgeDocument:
    title: str
    content: str
    source: str
    url: str | None = None
    path: str | None = None
    documents: list[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass(slots=True)
class Chunk:
    title: str
    content: str
    source: str
    chunk_id: int
