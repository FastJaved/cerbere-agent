from datetime import datetime
from pydantic import BaseModel


class DocumentChunk(BaseModel):
    document_id: str
    filename: str
    chunk_index: int
    chunk_text: str
    relevance_score: float
    source_page: int | None = None
    tags: list[str] = []


class IngestedDocument(BaseModel):
    document_id: str
    filename: str
    chunk_count: int
    uploaded_at: datetime
    tags: list[str] = []
