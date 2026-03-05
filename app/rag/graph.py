from typing import TypedDict

from app.rag.prompts import QUERY_TEMPLATE, SYSTEM_PROMPT


class RAGState(TypedDict):
    question: str
    org_id: str
    client_id: str | None
    parsed_query: str
    context: list[dict]
    answer: str
    sources: list[dict]


def parse_node(state: RAGState) -> dict:
    """Parse and refine the user's query."""
    return {"parsed_query": state["question"]}


def retrieve_node(state: RAGState) -> dict:
    """Retrieve relevant documents from vector store."""
    from app.rag.retriever import QdrantRetriever

    retriever = QdrantRetriever(
        org_id=state["org_id"],
        client_id=state.get("client_id"),
    )
    results = retriever.retrieve(state["parsed_query"])

    context = []
    sources = []
    for r in results:
        payload = r["payload"]
        context.append(payload)
        sources.append({
            "text": payload.get("text", ""),
            "source_type": payload.get("source_type"),
            "channel": payload.get("channel"),
            "author": payload.get("author"),
            "score": r["score"],
        })

    return {"context": context, "sources": sources}


def synthesize_node(state: RAGState) -> dict:
    """Generate answer from retrieved context using LLM."""
    context_text = "\n\n".join(
        f"[{c.get('source_type', 'unknown')} - #{c.get('channel', 'unknown')}] "
        f"({c.get('author', 'unknown')}): {c.get('text', '')}"
        for c in state["context"]
    )

    if not context_text.strip():
        return {
            "answer": "I don't have enough information to answer that question. "
            "Please make sure relevant data sources are connected and synced."
        }

    prompt = f"{SYSTEM_PROMPT}\n\n{QUERY_TEMPLATE.format(context=context_text, question=state['question'])}"

    from app.rag.llm import get_llm

    llm = get_llm()
    answer = llm.invoke(prompt)

    return {"answer": answer}


def build_rag_graph():
    """Build the RAG graph lazily to avoid importing langgraph at startup."""
    from langgraph.graph import END, StateGraph

    graph = StateGraph(RAGState)

    graph.add_node("parse", parse_node)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("synthesize", synthesize_node)

    graph.set_entry_point("parse")
    graph.add_edge("parse", "retrieve")
    graph.add_edge("retrieve", "synthesize")
    graph.add_edge("synthesize", END)

    return graph.compile()
