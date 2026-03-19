import uuid

from langchain_core.tools import tool


def _format_results(results: list[dict]) -> str:
    """Format Qdrant search results into readable text for the LLM."""
    if not results:
        return "No results found."

    formatted = []
    for i, r in enumerate(results, 1):
        payload = r["payload"]
        score = r["score"]
        source = payload.get("source_type", "unknown")
        channel = payload.get("channel", "unknown")
        author = payload.get("author", "unknown")
        text = payload.get("text", "")
        doc_id = payload.get("document_id", "")
        title = payload.get("title", "")

        header = f"[Result {i} | {source} | {channel} | by {author} | score: {score:.3f}]"
        if title:
            header += f"\nTitle: {title}"
        if doc_id:
            header += f"\nDocument ID: {doc_id}"
        formatted.append(f"{header}\n{text}")

    return "\n\n---\n\n".join(formatted)


def create_rag_tools(org_id: str, client_id: str | None = None) -> list:
    """Create RAG tools with org/client context baked in."""

    from app.rag.retriever import QdrantRetriever

    retriever = QdrantRetriever(org_id=org_id, client_id=client_id)

    @tool
    def search_slack(query: str) -> str:
        """Search through Slack messages. Use this when the question seems related
        to team conversations, decisions made in channels, or internal discussions."""
        results = retriever.retrieve(query, source_type="slack")
        return _format_results(results)

    @tool
    def search_gmail(query: str) -> str:
        """Search through Gmail emails. Use this when the question seems related
        to email communications, external correspondence, approvals, or formal decisions."""
        results = retriever.retrieve(query, source_type="gmail")
        return _format_results(results)

    @tool
    def search_all(query: str) -> str:
        """Search across ALL connected sources (Slack, Gmail, etc.). Use this when
        you're unsure which source has the answer, or when the question might need
        context from multiple sources."""
        results = retriever.retrieve(query, source_type=None)
        return _format_results(results)

    @tool
    def get_full_document(document_id: str) -> str:
        """Retrieve the full content of a specific document by its ID. Use this when
        a search result snippet is too short and you need the complete text to answer
        accurately. The document_id comes from search result metadata."""
        from sqlalchemy import select
        from app.db.session import SyncSessionFactory
        from app.models.ingested_document import IngestedDocument

        with SyncSessionFactory() as db:
            result = db.execute(
                select(IngestedDocument).where(
                    IngestedDocument.id == uuid.UUID(document_id),
                    IngestedDocument.org_id == uuid.UUID(org_id),
                )
            )
            doc = result.scalar_one_or_none()
            if not doc:
                return f"Document {document_id} not found."

            return (
                f"[Full Document | {doc.source_type} | {doc.channel or 'unknown'} | "
                f"by {doc.author or 'unknown'}]\n"
                f"Title: {doc.title or '(no title)'}\n\n"
                f"{doc.content}"
            )

    return [search_slack, search_gmail, search_all, get_full_document]
