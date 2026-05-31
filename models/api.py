import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))

    model_config = {
        "json_schema_extra": {
            "example": {"message": "Which clusters will reach their CPU limit within 6 months?"}
        }
    }


class ToolCallRecord(BaseModel):
    tool_name: str
    input_args: dict[str, Any]
    output_summary: str
    duration_ms: int


class DocumentSource(BaseModel):
    document_id: str
    filename: str
    chunk_text: str
    relevance_score: float


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    tool_calls_made: list[ToolCallRecord] = []
    sources: list[DocumentSource] | None = None
    tokens_used: int | None = None


class StreamChunk(BaseModel):
    type: Literal["token", "tool_call", "tool_result", "error", "done"]
    data: str
    metadata: dict[str, Any] = {}


class DocumentMetadata(BaseModel):
    document_id: str
    filename: str
    chunk_count: int
    uploaded_at: datetime
    tags: list[str] = []


class DocumentIngestResponse(BaseModel):
    document_id: str
    filename: str
    chunk_count: int
    status: Literal["indexed", "failed"]
