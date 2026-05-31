from typing import Literal

from langgraph.graph import END, START, StateGraph

from agent.nodes import make_nodes
from agent.state import AgentState
from agent.tools.alerts import make_alert_tools
from agent.tools.capacity import make_capacity_tools
from agent.tools.compliance import make_compliance_tools
from agent.tools.rag import make_rag_tools
from agent.tools.right_sizing import make_right_sizing_tools
from client.base import CerbereClientProtocol


def build_graph(client: CerbereClientProtocol, retriever=None):
    tools = (
        make_capacity_tools(client)
        + make_alert_tools(client)
        + make_right_sizing_tools(client)
        + make_compliance_tools(client)
        + make_rag_tools(retriever)
    )

    route_node, rag_retrieval_node, tool_calling_node, response_node, tool_node = make_nodes(
        tools=tools,
        retriever=retriever,
    )

    def after_route(state: AgentState) -> Literal["rag_retrieval", "tool_calling"]:
        if "compliance_rag" in state.get("domains", []):
            return "rag_retrieval"
        return "tool_calling"

    def after_tool_calling(state: AgentState) -> Literal["tools", "response"]:
        last_message = state["messages"][-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        return "response"

    graph = StateGraph(AgentState)

    graph.add_node("route", route_node)
    graph.add_node("rag_retrieval", rag_retrieval_node)
    graph.add_node("tool_calling", tool_calling_node)
    graph.add_node("tools", tool_node)
    graph.add_node("response", response_node)

    graph.add_edge(START, "route")
    graph.add_edge("rag_retrieval", "tool_calling")
    graph.add_edge("tools", "tool_calling")
    graph.add_edge("response", END)

    graph.add_conditional_edges("route", after_route, {"rag_retrieval": "rag_retrieval", "tool_calling": "tool_calling"})
    graph.add_conditional_edges("tool_calling", after_tool_calling, {"tools": "tools", "response": "response"})

    return graph.compile()
