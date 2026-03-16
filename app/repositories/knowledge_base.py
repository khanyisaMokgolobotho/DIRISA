import json
from dataclasses import asdict
from pathlib import Path

from app.models.knowledge import KnowledgeDocument


class KnowledgeBaseRepository:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> list[KnowledgeDocument]:
        if not self.path.exists():
            return []
        payload = json.loads(self.path.read_text(encoding="utf-8"))
        return [KnowledgeDocument(**item) for item in payload]

    def save(self, documents: list[KnowledgeDocument]) -> None:
        serialised = [asdict(document) for document in documents]
        self.path.write_text(
            json.dumps(serialised, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
