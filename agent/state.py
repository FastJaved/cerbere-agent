from typing import Annotated, Any
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    domains: list[str]
    rag_context: list[dict[str, Any]]
    tool_call_records: list[dict[str, Any]]
    session_id: str
    tokens_used: int | None
    error: str | None
