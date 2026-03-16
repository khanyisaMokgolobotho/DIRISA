import re
from collections import Counter

from app.models.knowledge import Chunk


TOKEN_PATTERN = re.compile(r"\w+")


class KeywordRetriever:
    def __init__(self) -> None:
        self._chunks: list[Chunk] = []
        self._chunk_tokens: list[Counter[str]] = []

    def build(self, chunks: list[Chunk]) -> None:
        self._chunks = chunks
        self._chunk_tokens = [Counter(self._tokenise(chunk.content)) for chunk in chunks]

    def retrieve(self, question: str, k: int = 3) -> list[Chunk]:
        if not self._chunks:
            return []
        query_tokens = Counter(self._tokenise(question))
        scored = []
        for chunk, chunk_tokens in zip(self._chunks, self._chunk_tokens, strict=False):
            score = sum(min(count, chunk_tokens[token]) for token, count in query_tokens.items())
            if score > 0:
                scored.append((score, chunk))
        scored.sort(key=lambda item: item[0], reverse=True)
        if not scored:
            return self._chunks[:k]
        return [chunk for _, chunk in scored[:k]]

    @staticmethod
    def _tokenise(text: str) -> list[str]:
        return [token.lower() for token in TOKEN_PATTERN.findall(text)]
