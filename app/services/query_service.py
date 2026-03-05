import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.query import Query
from app.rag.engine import RAGQueryEngine
from app.schemas.query import FeedbackRequest


async def submit_query(
    db: AsyncSession,
    org_id: uuid.UUID,
    user_id: uuid.UUID,
    question: str,
    client_id: uuid.UUID | None = None,
) -> Query:
    engine = RAGQueryEngine(db)
    return await engine.query(question, org_id, user_id, client_id)


async def get_query(db: AsyncSession, org_id: uuid.UUID, query_id: uuid.UUID) -> Query:
    result = await db.execute(
        select(Query).where(Query.id == query_id, Query.org_id == org_id)
    )
    query = result.scalar_one_or_none()
    if not query:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Query not found")
    return query


async def submit_feedback(
    db: AsyncSession, org_id: uuid.UUID, query_id: uuid.UUID, feedback: FeedbackRequest
) -> Query:
    query = await get_query(db, org_id, query_id)
    query.feedback_rating = feedback.rating
    query.feedback_text = feedback.text
    await db.commit()
    await db.refresh(query)
    return query


async def get_history(
    db: AsyncSession, org_id: uuid.UUID, user_id: uuid.UUID, limit: int = 20
) -> list[Query]:
    result = await db.execute(
        select(Query)
        .where(Query.org_id == org_id, Query.user_id == user_id)
        .order_by(Query.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())
