from app.models.knowledge import Chunk, KnowledgeDocument
from app.repositories.knowledge_base import KnowledgeBaseRepository
from app.services.chunking import TextChunker
from app.services.providers.wiki import WikiScraper
from app.services.retrieval import KeywordRetriever


class KnowledgeService:
    def __init__(
        self,
        repository: KnowledgeBaseRepository,
        chunker: TextChunker,
        retriever: KeywordRetriever,
        scraper: WikiScraper,
    ) -> None:
        self.repository = repository
        self.chunker = chunker
        self.retriever = retriever
        self.scraper = scraper
        self._documents: list[KnowledgeDocument] = self.repository.load()
        self._chunks: list[Chunk] = self.chunker.chunk_documents(self._documents)
        self.retriever.build(self._chunks)

    @property
    def documents(self) -> list[KnowledgeDocument]:
        return self._documents

    @property
    def chunks(self) -> list[Chunk]:
        return self._chunks

    def ingest_from_wiki(self, start_url: str) -> tuple[int, int]:
        self._documents = self.scraper.scrape(start_url)
        self.repository.save(self._documents)
        self._chunks = self.chunker.chunk_documents(self._documents)
        self.retriever.build(self._chunks)
        return len(self._documents), len(self._chunks)

    def retrieve_context(self, question: str, k: int) -> tuple[str, list[str]]:
        matches = self.retriever.retrieve(question, k)
        context = "\n\n".join(chunk.content for chunk in matches)
        sources = [chunk.title for chunk in matches]
        return context, sources
