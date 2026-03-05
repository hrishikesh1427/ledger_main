import uuid

from fastapi import APIRouter
from fastapi import Query as QueryParam

from app.dependencies import CurrentOrgId, CurrentUser, DBSession
from app.schemas.query import FeedbackRequest, QueryRequest, QueryResponse
from app.services import query_service

router = APIRouter()


@router.post("", response_model=QueryResponse)
async def submit_query(data: QueryRequest, db: DBSession, current_user: CurrentUser):
    return await query_service.submit_query(
        db, current_user.org_id, current_user.id, data.question, data.client_id
    )


# /history must come before /{query_id}
@router.get("/history", response_model=list[QueryResponse])
async def query_history(
    db: DBSession,
    current_user: CurrentUser,
    limit: int = QueryParam(20, ge=1, le=100),
):
    return await query_service.get_history(db, current_user.org_id, current_user.id, limit)


@router.get("/{query_id}", response_model=QueryResponse)
async def get_query(query_id: uuid.UUID, db: DBSession, org_id: CurrentOrgId):
    return await query_service.get_query(db, org_id, query_id)


@router.post("/{query_id}/feedback", response_model=QueryResponse)
async def submit_feedback(
    query_id: uuid.UUID, data: FeedbackRequest, db: DBSession, org_id: CurrentOrgId
):
    return await query_service.submit_feedback(db, org_id, query_id, data)
