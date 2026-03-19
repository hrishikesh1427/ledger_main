from app.ingestion.vector_store import search_vectors
from app.rag.embeddings import get_query_embedding


class QdrantRetriever:
    def __init__(self, org_id: str, client_id: str | None = None, top_k: int = 10):
        self.org_id = org_id
        self.client_id = client_id
        self.top_k = top_k

    def retrieve(
        self, query: str, source_type: str | None = None
    ) -> list[dict]:
        query_vector = get_query_embedding(query)
        results = search_vectors(
            query_vector=query_vector,
            org_id=self.org_id,
            client_id=self.client_id,
            source_type=source_type,
            limit=self.top_k,
        )
        return results
