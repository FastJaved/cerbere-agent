from typing import Annotated

from fastapi import APIRouter, Depends, UploadFile, File, Form

from api.deps import get_rag
from config import settings
from exceptions import DocumentNotFoundError, UnsupportedFileTypeError, FileTooLargeError
from models.api import DocumentIngestResponse, DocumentMetadata
from rag.ingestion import RagServices

router = APIRouter()

SUPPORTED_CONTENT_TYPES = {"application/pdf", "text/plain"}


@router.post("/upload", response_model=DocumentIngestResponse)
async def upload_document(
    file: Annotated[UploadFile, File(description="PDF or TXT compliance document")],
    tags: Annotated[str, Form(description="Comma-separated tags")] = "",
    rag: Annotated[RagServices, Depends(get_rag)] = None,
) -> DocumentIngestResponse:
    """Upload and index a compliance document for RAG retrieval."""
    if file.content_type not in SUPPORTED_CONTENT_TYPES:
        raise UnsupportedFileTypeError(file.content_type or "unknown")

    file_bytes = await file.read()
    if len(file_bytes) > settings.max_file_size_mb * 1024 * 1024:
        raise FileTooLargeError(settings.max_file_size_mb)

    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    result = await rag.ingest(file_bytes, file.filename or "unknown", tag_list)

    return DocumentIngestResponse(
        document_id=result.document_id,
        filename=result.filename,
        chunk_count=result.chunk_count,
        status="indexed",
    )


@router.get("", response_model=list[DocumentMetadata])
async def get_documents(rag: Annotated[RagServices, Depends(get_rag)] = None) -> list[DocumentMetadata]:
    """List all indexed documents."""
    return [
        DocumentMetadata(
            document_id=d["document_id"],
            filename=d["filename"],
            chunk_count=0,
            uploaded_at="2026-01-01T00:00:00Z",
            tags=d.get("tags", []),
        )
        for d in rag.list_docs()
    ]


@router.delete("/{document_id}", status_code=204)
async def remove_document(
    document_id: str,
    rag: Annotated[RagServices, Depends(get_rag)] = None,
) -> None:
    """Delete a document and all its indexed chunks."""
    if rag.delete_doc(document_id) == 0:
        raise DocumentNotFoundError(document_id)
