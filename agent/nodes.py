import json
import time
from typing import Any

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langgraph.prebuilt import ToolNode

from agent.state import AgentState
from config import settings


SYSTEM_PROMPT = """You are an AI assistant for infrastructure operations and compliance teams.
You have access to real-time data from a multi-provider infrastructure platform (VMware, Nutanix, Azure, Kubernetes).

Your capabilities:
- Query cluster capacity forecasts and saturation timelines
- Retrieve and analyse active alerts and incidents
- Find over/under-provisioned virtual machines
- Check infrastructure compliance status
- Search internal compliance and policy documents

Guidelines:
- Always use tools to fetch data before answering — never guess infrastructure details
- When asked about alerts on a specific asset, first get active alerts then check correlations
- Present numbers clearly: days remaining, percentages, asset names
- For compliance document questions, cite the source document and relevant excerpt
- Be concise but complete — ops teams need actionable information
"""

ROUTING_PROMPT = """Classify the user's message into one or more of these domains.
Respond with ONLY a JSON array of strings, nothing else.

Domains:
- "capacity"         — cluster CPU/memory saturation, capacity planning, runway
- "alerts"           — active alerts, incidents, what is broken, alert correlation
- "right_sizing"     — overprovisioned VMs, rightsizing, resource waste, cost optimisation
- "compliance_infra" — infrastructure compliance checks, pass/fail rates, non-compliant assets
- "compliance_rag"   — questions about policy documents, regulations, IT policies, audit rules

Examples:
"which clusters will hit CPU limit in 6 months?" -> ["capacity"]
"why are there so many alerts on prod-cluster-01?" -> ["alerts"]
"show me overprovisioned VMs" -> ["right_sizing"]
"what does our snapshot retention policy say?" -> ["compliance_rag"]
"are we compliant on encryption?" -> ["compliance_infra", "compliance_rag"]

User message: {message}"""


def make_nodes(tools: list, retriever=None):
    llm = ChatAnthropic(
        model=settings.anthropic_model,
        api_key=settings.anthropic_api_key,
    )

    routing_llm = ChatAnthropic(
        model=settings.anthropic_routing_model,
        api_key=settings.anthropic_api_key,
        max_tokens=64,
    )

    llm_with_tools = llm.bind_tools(tools)
    tool_node = ToolNode(tools)

    async def route_node(state: AgentState) -> dict[str, Any]:
        last_human = next(
            (m for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
            None,
        )
        if not last_human:
            return {"domains": [], "error": "No message found in state."}

        prompt = ROUTING_PROMPT.format(message=last_human.content)
        response = await routing_llm.ainvoke([HumanMessage(content=prompt)])

        try:
            domains = json.loads(response.content)
            if not isinstance(domains, list):
                domains = ["alerts"]
        except (json.JSONDecodeError, AttributeError):
            domains = ["alerts"]

        return {"domains": domains, "error": None, "tool_call_records": []}

    async def rag_retrieval_node(state: AgentState) -> dict[str, Any]:
        if retriever is None:
            return {"rag_context": []}

        last_human = next(
            (m for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
            None,
        )
        if not last_human:
            return {"rag_context": []}

        chunks = await retriever.retrieve(last_human.content, top_k=5)
        return {"rag_context": chunks}

    async def tool_calling_node(state: AgentState) -> dict[str, Any]:
        messages = list(state["messages"])

        rag_context = state.get("rag_context", [])
        if rag_context:
            chunks_text = "\n\n".join(
                f"[Source: {c.get('filename', 'unknown')}, relevance: {c.get('relevance_score', 0):.2f}]\n{c.get('chunk_text', '')}"
                for c in rag_context
            )
            system = SystemMessage(content=SYSTEM_PROMPT + f"\n\nRelevant document excerpts:\n{chunks_text}")
        else:
            system = SystemMessage(content=SYSTEM_PROMPT)

        messages = [system] + messages

        start = time.monotonic()
        response: AIMessage = await llm_with_tools.ainvoke(messages)
        duration_ms = int((time.monotonic() - start) * 1000)

        records = list(state.get("tool_call_records", []))
        if response.tool_calls:
            for tc in response.tool_calls:
                records.append({
                    "tool_name": tc["name"],
                    "input_args": tc["args"],
                    "output_summary": "",
                    "duration_ms": duration_ms,
                })

        return {"messages": [response], "tool_call_records": records}

    async def response_node(state: AgentState) -> dict[str, Any]:
        from langchain_core.messages import ToolMessage

        tool_messages: dict[str, str] = {}
        for m in state["messages"]:
            if isinstance(m, ToolMessage):
                tool_messages[m.name] = str(m.content)[:200]

        records = state.get("tool_call_records", [])
        updated = [
            {**r, "output_summary": tool_messages.get(r["tool_name"], "")}
            for r in records
        ]

        last_ai = next(
            (m for m in reversed(state["messages"]) if isinstance(m, AIMessage) and not m.tool_calls),
            None,
        )
        tokens = None
        if last_ai and hasattr(last_ai, "usage_metadata") and last_ai.usage_metadata:
            tokens = last_ai.usage_metadata.get("output_tokens")

        return {"tool_call_records": updated, "tokens_used": tokens}

    return route_node, rag_retrieval_node, tool_calling_node, response_node, tool_node
