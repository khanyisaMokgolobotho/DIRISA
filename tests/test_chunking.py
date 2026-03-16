from app.models.knowledge import KnowledgeDocument
from app.services.chunking import TextChunker


def test_chunk_text_uses_overlap() -> None:
    chunker = TextChunker(chunk_size=10, overlap=2)

    chunks = chunker.chunk_text("abcdefghijklmnopqrstuvwxyz")

    assert chunks == ["abcdefghij", "ijklmnopqr", "qrstuvwxyz", "yz"]


def test_chunk_documents_creates_chunk_metadata() -> None:
    chunker = TextChunker(chunk_size=12, overlap=4)
    documents = [KnowledgeDocument(title="Guide", content="DIRISA storage form", source="wiki")]

    chunks = chunker.chunk_documents(documents)

    assert chunks[0].title == "Guide"
    assert chunks[0].source == "wiki"
    assert chunks[0].chunk_id == 0
