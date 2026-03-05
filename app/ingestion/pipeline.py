import logging
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ingestion.chunker import chunk_text
from app.models.ingested_document import IngestedDocument

logger = logging.getLogger(__name__)


class IngestionPipeline:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def process_messages(
        self,
        org_id: str,
        integration_id: str,
        messages: list[dict],
    ):
        """Process raw messages: normalize → dedup → chunk → embed → store."""
        from app.ingestion.normalizer import normalize_message

        documents = []
        for msg in messages:
            source_type = msg.get("source_type", "slack")
            normalized = normalize_message(source_type, msg)
            documents.append(normalized)

        await self.process_documents(org_id, integration_id, documents)

    async def process_documents(
        self,
        org_id: str,
        integration_id: str,
        documents: list[dict],
        client_id: str | None = None,
    ):
        """Process normalized documents: dedup → chunk → embed → store."""
        if not documents:
            return

        # Dedup by content_hash
        hashes = [d["content_hash"] for d in documents]
        existing = await self.db.execute(
            select(IngestedDocument.content_hash).where(
                IngestedDocument.org_id == uuid.UUID(org_id),
                IngestedDocument.content_hash.in_(hashes),
            )
        )
        existing_hashes = set(existing.scalars().all())
        new_docs = [d for d in documents if d["content_hash"] not in existing_hashes]

        if not new_docs:
            logger.info("No new documents to process")
            return

        logger.info(f"Processing {len(new_docs)} new documents (skipped {len(documents) - len(new_docs)} duplicates)")

        # Chunk all documents
        all_chunks = []
        doc_records = []

        for doc in new_docs:
            chunks = chunk_text(doc["content"])
            doc_record = IngestedDocument(
                org_id=uuid.UUID(org_id),
                integration_id=uuid.UUID(integration_id) if integration_id else None,
                client_id=uuid.UUID(client_id) if client_id else None,
                source_type=doc["source_type"],
                source_id=doc["source_id"],
                title=doc.get("title"),
                content=doc["content"],
                content_hash=doc["content_hash"],
                author=doc.get("author"),
                channel=doc.get("channel"),
                message_ts=doc.get("message_ts"),
                metadata_=doc.get("metadata_"),
                chunk_count=len(chunks),
            )
            doc_records.append(doc_record)

            for i, chunk in enumerate(chunks):
                all_chunks.append({
                    "text": chunk,
                    "doc_index": len(doc_records) - 1,
                    "chunk_index": i,
                    "metadata": {
                        "source_type": doc["source_type"],
                        "source_id": doc["source_id"],
                        "author": doc.get("author"),
                        "channel": doc.get("channel"),
                        "title": doc.get("title"),
                    },
                })

        # Embed all chunks (lazy import to avoid loading torch at startup)
        from app.ingestion.embedder import embed_texts

        chunk_texts = [c["text"] for c in all_chunks]
        embeddings = embed_texts(chunk_texts)

        # Save to Postgres
        for record in doc_records:
            self.db.add(record)
        await self.db.flush()

        # Prepare Qdrant points
        points = []
        for i, (chunk, embedding) in enumerate(zip(all_chunks, embeddings)):
            doc_record = doc_records[chunk["doc_index"]]
            point_id = str(uuid.uuid4())
            points.append({
                "id": point_id,
                "vector": embedding,
                "payload": {
                    "org_id": org_id,
                    "client_id": client_id or str(doc_record.client_id or ""),
                    "document_id": str(doc_record.id),
                    "text": chunk["text"],
                    "source_type": chunk["metadata"]["source_type"],
                    "source_id": chunk["metadata"]["source_id"],
                    "author": chunk["metadata"].get("author"),
                    "channel": chunk["metadata"].get("channel"),
                    "title": chunk["metadata"].get("title"),
                    "chunk_index": chunk["chunk_index"],
                },
            })

        # Store in Qdrant
        from app.ingestion.vector_store import upsert_vectors

        if points:
            upsert_vectors(points)

        await self.db.commit()
        logger.info(f"Ingested {len(doc_records)} documents, {len(points)} chunks")
