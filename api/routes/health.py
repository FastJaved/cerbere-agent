from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from api.deps import get_cerbere_client, get_retriever
from client.base import CerbereClientProtocol
from config import settings
from rag.retriever import ChromaRetriever

router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    version: str
    demo_mode: bool


class ReadinessResponse(BaseModel):
    ready: bool
    cerbere_api: bool
    chromadb: bool
    llm: bool


@router.get("", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok", version=settings.app_version, demo_mode=settings.demo_mode)


@router.get("/ready", response_model=ReadinessResponse)
async def readiness(
    client: Annotated[CerbereClientProtocol, Depends(get_cerbere_client)],
    retriever: Annotated[ChromaRetriever, Depends(get_retriever)],
) -> ReadinessResponse:
    cerbere_ok = await client.ping()
    chroma_ok = await retriever.ping()
    llm_ok = bool(settings.anthropic_api_key)

    return ReadinessResponse(
        ready=cerbere_ok and chroma_ok and llm_ok,
        cerbere_api=cerbere_ok,
        chromadb=chroma_ok,
        llm=llm_ok,
    )
