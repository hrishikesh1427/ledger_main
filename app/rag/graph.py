import logging
from typing import Annotated

from typing_extensions import TypedDict

from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from app.rag.prompts import AGENT_SYSTEM_PROMPT

logger = logging.getLogger(__name__)

MAX_AGENT_ITERATIONS = 10


class AgenticRAGState(TypedDict):
    """State for the agentic RAG graph."""
    messages: Annotated[list, add_messages]


def build_rag_graph(org_id: str, client_id: str | None = None):
    """Build an agentic RAG graph with tool-calling LLM.

    The LLM decides what to search for, reads results, and iterates
    until it has enough context to answer the question.

    Graph structure:
        agent → (tool call?) → tools → agent → ... → END
    """
    from app.rag.tools import create_rag_tools
    from app.rag.llm import get_llm_with_tools

    tools = create_rag_tools(org_id, client_id)
    llm_with_tools = get_llm_with_tools(tools)

    def agent_node(state: AgenticRAGState) -> dict:
        """Invoke the LLM with current messages. It either calls a tool or gives a final answer."""
        response = llm_with_tools.invoke(state["messages"])
        return {"messages": [response]}

    # Build the graph
    graph = StateGraph(AgenticRAGState)

    # Add nodes
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(tools))

    # Set entry point
    graph.set_entry_point("agent")

    # Conditional edge: if agent called a tool → go to tools node, else → END
    graph.add_conditional_edges("agent", tools_condition)

    # After tools execute, go back to agent to reason about results
    graph.add_edge("tools", "agent")

    return graph.compile()


def extract_sources_from_messages(messages: list) -> list[dict]:
    """Extract source references from tool call results in the message history."""
    sources = []
    seen = set()

    for msg in messages:
        # Tool messages contain search results
        if hasattr(msg, "type") and msg.type == "tool":
            content = msg.content if isinstance(msg.content, str) else str(msg.content)
            # Parse result blocks
            for block in content.split("---"):
                block = block.strip()
                if not block or block == "No results found.":
                    continue
                # Extract metadata from result header
                if "[Result" in block:
                    lines = block.split("\n")
                    header = lines[0] if lines else ""
                    # Parse: [Result N | source | channel | by author | score: X.XXX]
                    parts = header.replace("[", "").replace("]", "").split("|")
                    if len(parts) >= 4:
                        source_type = parts[1].strip()
                        channel = parts[2].strip()
                        author_part = parts[3].strip()
                        author = author_part.replace("by ", "") if author_part.startswith("by ") else author_part

                        # Get text (everything after header lines)
                        text_lines = []
                        for line in lines[1:]:
                            if line.startswith("Title:") or line.startswith("Document ID:"):
                                continue
                            text_lines.append(line)
                        text = "\n".join(text_lines).strip()

                        key = f"{source_type}:{channel}:{text[:50]}"
                        if key not in seen:
                            seen.add(key)
                            sources.append({
                                "source_type": source_type,
                                "channel": channel,
                                "author": author,
                                "text": text[:200],
                            })

    return sources
