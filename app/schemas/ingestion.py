from pydantic import BaseModel, Field


class ScrapeRequest(BaseModel):
    start_url: str | None = Field(default=None, description="Override the default DIRISA wiki URL.")


class IngestResponse(BaseModel):
    message: str
    documents: int
    chunks: int
