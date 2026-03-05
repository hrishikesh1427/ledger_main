def get_query_embedding(text: str) -> list[float]:
    """Lazy-load embedding model to avoid importing torch at startup."""
    from app.ingestion.embedder import embed_query

    return embed_query(text)
