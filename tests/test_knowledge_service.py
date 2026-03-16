from app.services.knowledge import KnowledgeService


def test_ingest_from_wiki_builds_documents_and_chunks(knowledge_service: KnowledgeService) -> None:
    documents, chunks = knowledge_service.ingest_from_wiki("https://example.com/wiki")

    assert documents == 2
    assert chunks > 0
    assert len(knowledge_service.documents) == 2


def test_retrieve_context_returns_sources(knowledge_service: KnowledgeService) -> None:
    knowledge_service.ingest_from_wiki("https://example.com/wiki")

    context, sources = knowledge_service.retrieve_context("How do I request storage?", k=2)

    assert "application form" in context
    assert "DIRISA Storage Guide" in sources
