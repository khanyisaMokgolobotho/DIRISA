from collections.abc import Generator
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.dependencies import get_chat_service, get_knowledge_service
from app.main import create_app
from app.models.knowledge import KnowledgeDocument
from app.repositories.knowledge_base import KnowledgeBaseRepository
from app.services.chat import ChatService
from app.services.chunking import TextChunker
from app.services.knowledge import KnowledgeService
from app.services.providers.llm import StubLanguageModelClient
from app.services.retrieval import KeywordRetriever


class FakeWikiScraper:
    def scrape(self, start_url: str) -> list[KnowledgeDocument]:
        return [
            KnowledgeDocument(
                title="DIRISA Storage Guide",
                content="DIRISA storage requests are submitted through the online application form.",
                source="wiki",
                url=start_url,
            ),
            KnowledgeDocument(
                title="Account Support",
                content="Users can contact DIRISA support for account queries.",
                source="wiki",
                url=start_url,
            ),
        ]


@pytest.fixture
def knowledge_service() -> KnowledgeService:
    data_dir = Path("tests/.artifacts")
    data_dir.mkdir(parents=True, exist_ok=True)
    repository = KnowledgeBaseRepository(data_dir / f"knowledge-{uuid4().hex}.json")
    chunker = TextChunker(chunk_size=120, overlap=20)
    retriever = KeywordRetriever()
    scraper = FakeWikiScraper()
    return KnowledgeService(repository, chunker, retriever, scraper)


@pytest.fixture
def chat_service(knowledge_service: KnowledgeService) -> ChatService:
    knowledge_service.ingest_from_wiki("https://example.com/wiki")
    return ChatService(knowledge_service, StubLanguageModelClient())


@pytest.fixture
def client(chat_service: ChatService, knowledge_service: KnowledgeService) -> Generator[TestClient, None, None]:
    app = create_app()
    app.dependency_overrides[get_knowledge_service] = lambda: knowledge_service
    app.dependency_overrides[get_chat_service] = lambda: chat_service
    with TestClient(app) as test_client:
        yield test_client
