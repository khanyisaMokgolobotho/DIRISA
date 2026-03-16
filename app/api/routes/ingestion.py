from fastapi import APIRouter, Depends

from app.core.config import get_settings
from app.dependencies import get_knowledge_service
from app.schemas.ingestion import IngestResponse, ScrapeRequest
from app.services.knowledge import KnowledgeService

router = APIRouter(prefix="/api/ingestion", tags=["ingestion"])


@router.post("/wiki", response_model=IngestResponse)
def ingest_wiki(
    request: ScrapeRequest,
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
) -> IngestResponse:
    settings = get_settings()
    start_url = request.start_url or settings.wiki_start_url
    documents, chunks = knowledge_service.ingest_from_wiki(start_url)
    return IngestResponse(
        message="Wiki ingestion completed.",
        documents=documents,
        chunks=chunks,
    )
