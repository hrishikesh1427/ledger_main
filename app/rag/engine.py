import uuid
import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.query import Query

logger = logging.getLogger(__name__)


class RAGQueryEngine:
    def __init__(self, db: AsyncSession):
        self.db = db
        self._graph = None

    @property
    def graph(self):
        if self._graph is None:
            from app.rag.graph import build_rag_graph

            self._graph = build_rag_graph()
        return self._graph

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
            # Run the RAG graph
            result = self.graph.invoke({
                "question": question,
                "org_id": str(org_id),
                "client_id": str(client_id) if client_id else None,
                "parsed_query": "",
                "context": [],
                "answer": "",
                "sources": [],
            })

            query_record.answer = result["answer"]
            query_record.sources = result.get("sources", [])
            query_record.status = "completed"

        except Exception as e:
            logger.exception("RAG query failed")
            query_record.answer = f"An error occurred while processing your query: {str(e)}"
            query_record.status = "error"

        await self.db.commit()
        await self.db.refresh(query_record)
        return query_record
