import uuid
import math

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.client import Client
from app.models.commitment import Commitment
from app.models.health_score import HealthScore
from app.schemas.client import ClientCreate, ClientUpdate


async def list_clients(
    db: AsyncSession,
    org_id: uuid.UUID,
    page: int = 1,
    page_size: int = 20,
    status_filter: str | None = None,
    search: str | None = None,
) -> dict:
    query = select(Client).where(Client.org_id == org_id)

    if status_filter:
        query = query.where(Client.status == status_filter)
    if search:
        query = query.where(Client.name.ilike(f"%{search}%"))

    # Count
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    # Paginate
    query = query.offset((page - 1) * page_size).limit(page_size).order_by(Client.created_at.desc())
    result = await db.execute(query)
    items = list(result.scalars().all())

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": math.ceil(total / page_size) if total > 0 else 0,
    }


async def create_client(db: AsyncSession, org_id: uuid.UUID, data: ClientCreate) -> Client:
    client = Client(
        org_id=org_id,
        name=data.name,
        status=data.status,
        primary_contact=data.primary_contact,
        contact_email=data.contact_email,
        description=data.description,
        metadata_=data.metadata,
        channel_mappings=data.channel_mappings,
    )
    db.add(client)
    await db.commit()
    await db.refresh(client)
    return client


async def get_client(db: AsyncSession, org_id: uuid.UUID, client_id: uuid.UUID) -> Client:
    result = await db.execute(
        select(Client).where(Client.id == client_id, Client.org_id == org_id)
    )
    client = result.scalar_one_or_none()
    if not client:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found")
    return client


async def update_client(
    db: AsyncSession, org_id: uuid.UUID, client_id: uuid.UUID, data: ClientUpdate
) -> Client:
    client = await get_client(db, org_id, client_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        if field == "metadata":
            setattr(client, "metadata_", value)
        else:
            setattr(client, field, value)
    await db.commit()
    await db.refresh(client)
    return client


async def delete_client(db: AsyncSession, org_id: uuid.UUID, client_id: uuid.UUID) -> None:
    client = await get_client(db, org_id, client_id)
    await db.delete(client)
    await db.commit()


async def get_commitments(
    db: AsyncSession, org_id: uuid.UUID, client_id: uuid.UUID
) -> list[Commitment]:
    await get_client(db, org_id, client_id)  # Verify access
    result = await db.execute(
        select(Commitment).where(
            Commitment.client_id == client_id, Commitment.org_id == org_id
        )
    )
    return list(result.scalars().all())


async def get_health_scores(
    db: AsyncSession, org_id: uuid.UUID, client_id: uuid.UUID
) -> list[HealthScore]:
    await get_client(db, org_id, client_id)  # Verify access
    result = await db.execute(
        select(HealthScore)
        .where(HealthScore.client_id == client_id, HealthScore.org_id == org_id)
        .order_by(HealthScore.scored_at.desc())
        .limit(10)
    )
    return list(result.scalars().all())
