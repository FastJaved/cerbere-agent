from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from pathlib import Path

import chromadb
import fitz
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer

from config import settings
from exceptions import DocumentIngestError
from rag.schemas import IngestedDocument

COLLECTION_NAME = "compliance_docs"


class RagServices:
    """Owns the embedding model and ChromaDB collection. Lives on app.state.rag."""

    def __init__(self) -> None:
        self._model: SentenceTransformer | None = None
        self._client: chromadb.PersistentClient | None = None
        self._collection: chromadb.Collection | None = None
        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            print(f"Loading embedding model '{settings.embedding_model}'...")
            self._model = SentenceTransformer(settings.embedding_model)
            print("Embedding model loaded.")
        return self._model

    @property
    def collection(self) -> chromadb.Collection:
        if self._collection is None:
            self._client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
            self._collection = self._client.get_or_create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    async def ingest(
        self,
        file_bytes: bytes,
        filename: str,
        tags: list[str] | None = None,
    ) -> IngestedDocument:
        """Parse, chunk, embed, and store a document. Re-ingesting the same file is idempotent."""
        document_id = hashlib.sha256(file_bytes).hexdigest()[:16]
        tags = tags or []

        raw_pages = self._parse(file_bytes, filename)
        chunks = self._chunk(raw_pages)

        if not chunks:
            raise DocumentIngestError(f"No text content found in '{filename}'.")

        texts = [text for text, _ in chunks]
        page_nums = [page for _, page in chunks]
        embeddings = self._embed(texts)

        self._store(
            document_id=document_id,
            filename=filename,
            texts=texts,
            embeddings=embeddings,
            page_nums=page_nums,
            tags=tags,
        )

        return IngestedDocument(
            document_id=document_id,
            filename=filename,
            chunk_count=len(chunks),
            uploaded_at=datetime.now(timezone.utc),
            tags=tags,
        )

    async def ingest_path(self, path: Path, tags: list[str] | None = None) -> IngestedDocument:
        return await self.ingest(path.read_bytes(), path.name, tags)

    def list_docs(self) -> list[dict]:
        result = self.collection.get(include=["metadatas"])
        seen: dict[str, dict] = {}
        for meta in result["metadatas"]:
            doc_id = meta["document_id"]
            if doc_id not in seen:
                seen[doc_id] = {
                    "document_id": doc_id,
                    "filename": meta["filename"],
                    "tags": meta.get("tags", "").split(",") if meta.get("tags") else [],
                }
        return list(seen.values())

    def delete_doc(self, document_id: str) -> int:
        result = self.collection.get(
            where={"document_id": document_id},
            include=["metadatas"],
        )
        if not result["ids"]:
            return 0
        self.collection.delete(ids=result["ids"])
        return len(result["ids"])

    def ping(self) -> bool:
        try:
            _ = self.collection
            return True
        except Exception:
            return False

    def _parse(self, file_bytes: bytes, filename: str) -> list[tuple[str, int]]:
        if filename.lower().endswith(".pdf"):
            return self._parse_pdf(file_bytes)
        return self._parse_txt(file_bytes)

    def _parse_pdf(self, file_bytes: bytes) -> list[tuple[str, int]]:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        return [(page.get_text(), page.number + 1) for page in doc if page.get_text().strip()]

    def _parse_txt(self, file_bytes: bytes) -> list[tuple[str, int]]:
        text = file_bytes.decode("utf-8", errors="replace")
        return [(text, 1)] if text.strip() else []

    def _chunk(self, pages: list[tuple[str, int]]) -> list[tuple[str, int]]:
        result: list[tuple[str, int]] = []
        for page_text, page_num in pages:
            for chunk_text in self._splitter.split_text(page_text):
                result.append((chunk_text, page_num))
        return result

    def _embed(self, texts: list[str]) -> list[list[float]]:
        return self.model.encode(texts, batch_size=32, show_progress_bar=False).tolist()

    def _store(
        self,
        document_id: str,
        filename: str,
        texts: list[str],
        embeddings: list[list[float]],
        page_nums: list[int],
        tags: list[str],
    ) -> None:
        ids = [
            hashlib.sha256(f"{document_id}:{i}".encode()).hexdigest()[:32]
            for i in range(len(texts))
        ]
        metadatas = [
            {
                "document_id": document_id,
                "filename": filename,
                "chunk_index": i,
                "source_page": page_nums[i],
                "tags": ",".join(tags),
            }
            for i in range(len(texts))
        ]
        self.collection.upsert(ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas)
