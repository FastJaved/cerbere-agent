# cerbere-agent

[![Watch the demo](https://img.youtube.com/vi/oHYXdOKHIt8/maxresdefault.jpg)](https://youtu.be/oHYXdOKHIt8)
*Click to watch the demo*

AI agent for infrastructure operations and compliance teams, built on top of [Float](https://flo8t.com) (formerly Cerbere), an infrastructure monitoring and optimisation platform I built.

Ask natural-language questions about your infrastructure. The agent calls Float's REST API in real time, reasons across the results, and answers in plain English. You can also upload your own compliance or policy documents (PDF or plain text) and ask questions about them. The agent retrieves the relevant sections and cites the source.

```
"Which clusters will hit their CPU limit in 6 months?"
"Why are there so many alerts on prod-cluster-01?"
"Show me VMs overprovisioned by more than 50% CPU."
"What does our IT policy say about snapshot retention?"
"What does DORA say about our patch management obligations?"
```

A chat UI is available at `http://localhost:8000` once the server is running.

---

## Architecture

```
Browser / curl
    |
    v
FastAPI :8000
    |
    v
LangGraph Agent
    |-- route_node          classifies intent (capacity / alerts / right_sizing / compliance_rag)
    |-- rag_retrieval_node  pre-fetches ChromaDB chunks for document questions
    |-- tool_calling_node   Claude claude-sonnet-4-6 + 7 tools (ReAct loop)
    |-- ToolNode            executes tool calls concurrently
    +-- response_node       packages final answer
         |
         |-- Float API (live) or MockCerbereClient (demo mode)
         +-- ChromaDB (local, offline embeddings)
```

**Tools:**

| Tool | What it does |
|------|-------------|
| `get_clusters_capacity_forecast` | CPU/memory saturation timelines per cluster |
| `get_active_alerts` | Active alerts filtered by severity / asset type |
| `get_alert_correlation` | Correlated alerts for root cause analysis |
| `get_overprovisioned_vms` | VMs with excess CPU/memory allocation |
| `get_compliance_overview` | Pass/fail rates for all compliance checks |
| `get_compliance_check_detail` | Non-compliant assets for a specific check |
| `search_compliance_documents` | Semantic search over uploaded policy docs (RAG) |

---

## Quickstart

```bash
git clone https://github.com/your-username/cerbere-agent
cd cerbere-agent

cp .env.example .env
# Set ANTHROPIC_API_KEY in .env

pip install uv
uv sync

fastapi dev main.py
```

Open `http://localhost:8000` for the chat UI, or `http://localhost:8000/docs` for the API.

**Demo mode** (`DEMO_MODE=true`, the default) uses mock infrastructure data and auto-ingests two sample compliance documents on first startup. No Float instance is required.

---

## Connecting to a live Float instance

Set `DEMO_MODE=false` in `.env` and provide credentials:

```env
DEMO_MODE=false
CERBERE_API_URL=https://your-float-instance.com
CERBERE_JWT_TOKEN=your-jwt-token
```

---

## Upload your own documents

```bash
curl -X POST localhost:8000/documents/upload \
  -F "file=@your_policy.pdf" \
  -F "tags=compliance,gdpr"
```

Once indexed, the agent can answer questions about the document immediately. Documents are embedded locally using `all-MiniLM-L6-v2` so no content leaves your network.

---

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | required | Anthropic API key |
| `DEMO_MODE` | `true` | Use mock data and auto-ingest sample docs |
| `CERBERE_API_URL` | `http://localhost:5000` | Float API URL (when `DEMO_MODE=false`) |
| `CERBERE_JWT_TOKEN` | | JWT token for Float API auth |
| `ANTHROPIC_MODEL` | `claude-sonnet-4-6` | Main agent model |
| `RAG_MAX_DISTANCE` | `0.65` | Cosine distance cutoff for RAG retrieval |
| `CHUNK_SIZE` | `800` | Document chunk size in characters |
| `MAX_FILE_SIZE_MB` | `10` | Max upload size |

---

## API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Chat UI |
| `/chat` | POST | Send a message, get a complete response |
| `/chat/stream` | POST | Same, streamed as SSE |
| `/documents/upload` | POST | Upload and index a PDF or TXT document |
| `/documents` | GET | List indexed documents |
| `/documents/{id}` | DELETE | Remove a document |
| `/health` | GET | App version and mode |
| `/health/ready` | GET | Live dependency probes |

---

## Tech stack

- [LangGraph](https://langchain-ai.github.io/langgraph/) — stateful agent graph with ReAct loop
- [FastAPI](https://fastapi.tiangolo.com/) — async API with Pydantic v2
- [Anthropic Claude](https://www.anthropic.com/) — `claude-sonnet-4-6` for reasoning, `claude-haiku` for routing
- [ChromaDB](https://www.trychroma.com/) — local persistent vector store
- [sentence-transformers](https://www.sbert.net/) — offline embeddings (`all-MiniLM-L6-v2`)
- [httpx](https://www.python-httpx.org/) — async HTTP client
- [pymupdf](https://pymupdf.readthedocs.io/) — PDF text extraction

---

## Project structure

```
cerbere-agent/
|-- main.py               FastAPI app + lifespan
|-- config.py             Pydantic BaseSettings
|-- exceptions.py         Domain exceptions + central handler
|-- agent/
|   |-- graph.py          LangGraph graph definition
|   |-- nodes.py          Node functions (route, rag_retrieval, tool_calling, response)
|   |-- state.py          AgentState TypedDict
|   +-- tools/            One file per domain
|-- api/
|   |-- deps.py           Dependency injection
|   +-- routes/           chat.py, documents.py, health.py
|-- client/
|   |-- base.py           CerbereClientProtocol
|   |-- cerbere_client.py Real httpx async client
|   +-- mock_client.py    Demo mock backed by fixtures
|-- demo/
|   |-- fixtures.py       Mock infrastructure data
|   +-- sample_docs/      Auto-ingested compliance documents
|-- models/
|   |-- api.py            Request/response models
|   +-- cerbere.py        Float API response shapes
+-- rag/
    |-- ingestion.py      RagServices: parse, chunk, embed, store
    |-- retriever.py      ChromaRetriever: semantic search
    +-- schemas.py        DocumentChunk, IngestedDocument
```
