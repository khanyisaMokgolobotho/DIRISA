from functools import lru_cache

from app.core.config import get_settings
from app.repositories.knowledge_base import KnowledgeBaseRepository
from app.services.chat import ChatService
from app.services.chunking import TextChunker
from app.services.knowledge import KnowledgeService
from app.services.providers.llm import OllamaHttpClient
from app.services.providers.wiki import BasicWikiScraper
from app.services.retrieval import KeywordRetriever


@lru_cache
def get_knowledge_service() -> KnowledgeService:
    settings = get_settings()
    repository = KnowledgeBaseRepository(settings.knowledge_base_file)
    chunker = TextChunker(settings.chunk_size, settings.chunk_overlap)
    retriever = KeywordRetriever()
    scraper = BasicWikiScraper()
    return KnowledgeService(repository, chunker, retriever, scraper)


@lru_cache
def get_chat_service() -> ChatService:
    settings = get_settings()
    llm_client = OllamaHttpClient(settings.ollama_base_url, settings.ollama_model)
    return ChatService(get_knowledge_service(), llm_client)
