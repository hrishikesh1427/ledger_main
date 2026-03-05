import uuid

from fastapi import APIRouter, Query

from app.dependencies import CurrentOrgId, DBSession
from app.schemas.client import (
    ClientCreate,
    ClientResponse,
    ClientUpdate,
    CommitmentResponse,
    HealthScoreResponse,
)
from app.schemas.common import PaginatedResponse
from app.services import client_service

router = APIRouter()


@router.get("", response_model=PaginatedResponse[ClientResponse])
async def list_clients(
    db: DBSession,
    org_id: CurrentOrgId,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    search: str | None = None,
):
    return await client_service.list_clients(db, org_id, page, page_size, status, search)


@router.post("", response_model=ClientResponse, status_code=201)
async def create_client(data: ClientCreate, db: DBSession, org_id: CurrentOrgId):
    return await client_service.create_client(db, org_id, data)


@router.get("/{client_id}", response_model=ClientResponse)
async def get_client(client_id: uuid.UUID, db: DBSession, org_id: CurrentOrgId):
    return await client_service.get_client(db, org_id, client_id)


@router.patch("/{client_id}", response_model=ClientResponse)
async def update_client(
    client_id: uuid.UUID, data: ClientUpdate, db: DBSession, org_id: CurrentOrgId
):
    return await client_service.update_client(db, org_id, client_id, data)


@router.delete("/{client_id}", status_code=204)
async def delete_client(client_id: uuid.UUID, db: DBSession, org_id: CurrentOrgId):
    await client_service.delete_client(db, org_id, client_id)


@router.get("/{client_id}/commitments", response_model=list[CommitmentResponse])
async def get_commitments(client_id: uuid.UUID, db: DBSession, org_id: CurrentOrgId):
    return await client_service.get_commitments(db, org_id, client_id)


@router.get("/{client_id}/health", response_model=list[HealthScoreResponse])
async def get_health_scores(client_id: uuid.UUID, db: DBSession, org_id: CurrentOrgId):
    return await client_service.get_health_scores(db, org_id, client_id)
