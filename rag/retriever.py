from __future__ import annotations

from config import settings
from rag.schemas import DocumentChunk


class ChromaRetriever:
    """Semantic search over indexed documents. Drops chunks with cosine distance > rag_max_distance."""

    def __init__(self, rag: "RagServices") -> None:  # noqa: F821
        self._rag = rag

    async def retrieve(self, query: str, top_k: int | None = None) -> list[DocumentChunk]:
        k = top_k or settings.rag_default_top_k
        query_embedding = self._rag.model.encode([query]).tolist()

        results = self._rag.collection.query(
            query_embeddings=query_embedding,
            n_results=k,
            include=["documents", "metadatas", "distances"],
        )

        chunks: list[DocumentChunk] = []
        for doc_id, text, meta, distance in zip(
            results["ids"][0],
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            if distance > settings.rag_max_distance:
                continue
            chunks.append(DocumentChunk(
                document_id=meta["document_id"],
                filename=meta["filename"],
                chunk_index=meta["chunk_index"],
                chunk_text=text,
                relevance_score=round(1.0 - distance, 3),
                source_page=meta.get("source_page"),
                tags=meta.get("tags", "").split(",") if meta.get("tags") else [],
            ))

        return chunks

    async def ping(self) -> bool:
        try:
            return self._rag.ping()
        except Exception:
            return False
