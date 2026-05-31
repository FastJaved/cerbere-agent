from typing import Annotated, AsyncGenerator

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage, AIMessage

from agent.state import AgentState
from api.deps import get_graph
from exceptions import AgentError
from models.api import ChatRequest, ChatResponse, StreamChunk, ToolCallRecord

router = APIRouter()


def _build_initial_state(request: ChatRequest) -> AgentState:
    return AgentState(
        messages=[HumanMessage(content=request.message)],
        domains=[],
        rag_context=[],
        tool_call_records=[],
        tokens_used=None,
        session_id=request.session_id,
        error=None,
    )


def _extract_response(final_state: AgentState, session_id: str) -> ChatResponse:
    final_ai_message = next(
        (m for m in reversed(final_state["messages"]) if isinstance(m, AIMessage) and not m.tool_calls),
        None,
    )
    reply = final_ai_message.content if final_ai_message else "No response generated."
    tool_calls = [ToolCallRecord(**r) for r in final_state.get("tool_call_records", [])]

    return ChatResponse(
        session_id=session_id,
        reply=reply,
        tool_calls_made=tool_calls,
        tokens_used=final_state.get("tokens_used"),
    )


@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    graph: Annotated[object, Depends(get_graph)],
) -> ChatResponse:
    """Send a message to the agent and get a complete response."""
    if not request.message.strip():
        return ChatResponse(session_id=request.session_id, reply="Please enter a message.")

    try:
        initial_state = _build_initial_state(request)
        final_state = await graph.ainvoke(initial_state)
        return _extract_response(final_state, request.session_id)
    except Exception as exc:
        raise AgentError(f"Agent failed: {exc}") from exc


@router.post("/stream")
async def chat_stream(
    request: ChatRequest,
    graph: Annotated[object, Depends(get_graph)],
) -> StreamingResponse:
    """Stream the agent's response as Server-Sent Events."""

    async def event_stream() -> AsyncGenerator[str, None]:
        def sse(chunk: StreamChunk) -> str:
            return f"data: {chunk.model_dump_json()}\n\n"

        try:
            initial_state = _build_initial_state(request)

            async for event in graph.astream_events(initial_state, version="v2"):
                kind = event["event"]
                name = event.get("name", "")
                node = event.get("metadata", {}).get("langgraph_node", "")

                if kind == "on_chat_model_stream":
                    if node == "route":
                        continue

                    chunk_data = event["data"].get("chunk")
                    if not chunk_data:
                        continue

                    content = chunk_data.content
                    if isinstance(content, list):
                        text = "".join(
                            block.get("text", "")
                            for block in content
                            if isinstance(block, dict) and block.get("type") == "text"
                        )
                    else:
                        text = str(content) if content else ""

                    if text:
                        yield sse(StreamChunk(type="token", data=text))

                elif kind == "on_tool_start":
                    yield sse(StreamChunk(
                        type="tool_call",
                        data=f"Calling {name}...",
                        metadata={"tool_name": name, "input_args": event.get("data", {}).get("input", {})},
                    ))

                elif kind == "on_tool_end":
                    output = event.get("data", {}).get("output")
                    raw = output.content if hasattr(output, "content") else str(output)
                    summary = raw[:200] if isinstance(raw, str) else str(raw)[:200]
                    yield sse(StreamChunk(type="tool_result", data=summary, metadata={"tool_name": name}))

            yield sse(StreamChunk(type="done", data=""))

        except Exception as e:
            yield sse(StreamChunk(type="error", data=str(e)))

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
