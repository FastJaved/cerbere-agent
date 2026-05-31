from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.router import router
from config import settings
from exceptions import register_exception_handlers

SAMPLE_DOCS_DIR = Path(__file__).parent / "demo" / "sample_docs"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    from client.cerbere_client import CerbereAPIClient
    from client.mock_client import MockCerbereClient
    from agent.graph import build_graph
    from rag.ingestion import RagServices
    from rag.retriever import ChromaRetriever

    rag = RagServices()
    retriever = ChromaRetriever(rag)

    if settings.demo_mode:
        existing = rag.collection.count()
        if existing == 0:
            print("Demo mode: ingesting sample compliance documents...")
            for doc_path in sorted(SAMPLE_DOCS_DIR.glob("*.txt")):
                result = await rag.ingest_path(doc_path, tags=["demo"])
                print(f"  Ingested '{result.filename}' -> {result.chunk_count} chunks")
        else:
            print(f"Demo mode: ChromaDB already has {existing} chunks, skipping ingest.")

    client = MockCerbereClient() if settings.demo_mode else CerbereAPIClient()

    _app.state.rag = rag
    _app.state.retriever = retriever
    _app.state.client = client
    _app.state.graph = build_graph(client, retriever=retriever)

    print(f"Starting {settings.app_name} v{settings.app_version}")
    print(f"Demo mode: {settings.demo_mode}")
    print("Agent graph ready.")

    yield

    if hasattr(client, "close"):
        await client.close()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI agent for infrastructure Q&A.",
    lifespan=lifespan,
)

register_exception_handlers(app)
app.include_router(router)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", include_in_schema=False)
async def index() -> FileResponse:
    return FileResponse("static/index.html")
