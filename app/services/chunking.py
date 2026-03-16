from app.models.knowledge import Chunk, KnowledgeDocument


class TextChunker:
    def __init__(self, chunk_size: int = 500, overlap: int = 100) -> None:
        if overlap >= chunk_size:
            raise ValueError("overlap must be smaller than chunk_size")
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_text(self, text: str) -> list[str]:
        if not text:
            return []
        chunks: list[str] = []
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            chunks.append(text[start:end])
            start += self.chunk_size - self.overlap
        return chunks

    def chunk_documents(self, documents: list[KnowledgeDocument]) -> list[Chunk]:
        chunked_documents: list[Chunk] = []
        for document in documents:
            for index, chunk in enumerate(self.chunk_text(document.content)):
                chunked_documents.append(
                    Chunk(
                        title=document.title,
                        content=chunk,
                        source=document.source,
                        chunk_id=index,
                    )
                )
        return chunked_documents
