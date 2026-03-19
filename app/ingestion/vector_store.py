import logging
import uuid

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchValue,
    PointStruct,
    VectorParams,
)

from app.config import settings

logger = logging.getLogger(__name__)

_client: QdrantClient | None = None

VECTOR_DIM = 384


def get_qdrant_client() -> QdrantClient:
    global _client
    if _client is None:
        if settings.qdrant_url:
            # Qdrant Cloud
            _client = QdrantClient(
                url=settings.qdrant_url,
                api_key=settings.qdrant_api_key or None,
            )
        else:
            # Local Qdrant
            _client = QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)
    return _client


def ensure_collection():
    client = get_qdrant_client()
    collections = [c.name for c in client.get_collections().collections]
    if settings.qdrant_collection not in collections:
        client.create_collection(
            collection_name=settings.qdrant_collection,
            vectors_config=VectorParams(size=VECTOR_DIM, distance=Distance.COSINE),
        )
        logger.info(f"Created Qdrant collection: {settings.qdrant_collection}")


def upsert_vectors(
    points: list[dict],
):
    """Upsert vectors to Qdrant.

    Each point: {"id": str, "vector": list[float], "payload": dict}
    """
    client = get_qdrant_client()
    ensure_collection()

    qdrant_points = [
        PointStruct(
            id=p["id"],
            vector=p["vector"],
            payload=p["payload"],
        )
        for p in points
    ]

    client.upsert(
        collection_name=settings.qdrant_collection,
        points=qdrant_points,
    )


def search_vectors(
    query_vector: list[float],
    org_id: str,
    client_id: str | None = None,
    source_type: str | None = None,
    limit: int = 10,
) -> list[dict]:
    client = get_qdrant_client()

    conditions = [FieldCondition(key="org_id", match=MatchValue(value=org_id))]
    if client_id:
        conditions.append(FieldCondition(key="client_id", match=MatchValue(value=client_id)))
    if source_type:
        conditions.append(FieldCondition(key="source_type", match=MatchValue(value=source_type)))

    results = client.search(
        collection_name=settings.qdrant_collection,
        query_vector=query_vector,
        query_filter=Filter(must=conditions),
        limit=limit,
    )

    return [
        {
            "id": str(r.id),
            "score": r.score,
            "payload": r.payload,
        }
        for r in results
    ]


def delete_by_org(org_id: str):
    client = get_qdrant_client()
    client.delete(
        collection_name=settings.qdrant_collection,
        points_selector=Filter(
            must=[FieldCondition(key="org_id", match=MatchValue(value=org_id))]
        ),
    )
