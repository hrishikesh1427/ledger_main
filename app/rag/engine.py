import uuid
import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.query import Query

logger = logging.getLogger(__name__)


class RAGQueryEngine:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def query(
        self,
        question: str,
        org_id: uuid.UUID,
        user_id: uuid.UUID,
        client_id: uuid.UUID | None = None,
    ) -> Query:
        # Create query record
        query_record = Query(
            org_id=org_id,
            user_id=user_id,
            question=question,
            status="processing",
            client_id=client_id,
        )
        self.db.add(query_record)
        await self.db.flush()

        try:
            from app.rag.graph import build_rag_graph, extract_sources_from_messages
            from app.rag.prompts import AGENT_SYSTEM_PROMPT
            from langchain_core.messages import HumanMessage, SystemMessage

            # Build a per-query graph with org/client context
            graph = build_rag_graph(
                org_id=str(org_id),
                client_id=str(client_id) if client_id else None,
            )

            # Run the agentic graph
            result = graph.invoke(
                {
                    "messages": [
                        SystemMessage(content=AGENT_SYSTEM_PROMPT),
                        HumanMessage(content=question),
                    ],
                },
                config={"recursion_limit": 10},
            )

            # Extract the final answer from the last AI message
            final_messages = result["messages"]
            final_answer = ""
            for msg in reversed(final_messages):
                if hasattr(msg, "type") and msg.type == "ai" and msg.content:
                    # Skip messages that are just tool calls with no text
                    if isinstance(msg.content, str) and msg.content.strip():
                        final_answer = msg.content
                        break

            if not final_answer:
                final_answer = (
                    "I wasn't able to find enough information to answer your question. "
                    "Please make sure relevant data sources are connected and synced."
                )

            query_record.answer = final_answer
            query_record.sources = extract_sources_from_messages(final_messages)
            query_record.status = "completed"

        except Exception as e:
            logger.exception("RAG query failed")
            query_record.answer = f"An error occurred while processing your query: {str(e)}"
            query_record.status = "error"

        await self.db.commit()
        await self.db.refresh(query_record)
        return query_record
