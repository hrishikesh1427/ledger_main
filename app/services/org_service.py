import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.passwords import hash_password
from app.models.organization import Organization
from app.models.user import User
from app.schemas.organization import OrgUpdate, InviteMemberRequest


async def get_org(db: AsyncSession, org_id: uuid.UUID) -> Organization:
    org = await db.get(Organization, org_id)
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")
    return org


async def update_org(db: AsyncSession, org_id: uuid.UUID, data: OrgUpdate) -> Organization:
    org = await get_org(db, org_id)
    if data.name is not None:
        org.name = data.name
    if data.slug is not None:
        org.slug = data.slug
    await db.commit()
    await db.refresh(org)
    return org


async def list_members(db: AsyncSession, org_id: uuid.UUID) -> list[User]:
    result = await db.execute(select(User).where(User.org_id == org_id))
    return list(result.scalars().all())


async def invite_member(
    db: AsyncSession, org_id: uuid.UUID, data: InviteMemberRequest
) -> User:
    # Check email not taken
    existing = await db.execute(select(User).where(User.email == data.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already in use")

    user = User(
        org_id=org_id,
        email=data.email,
        full_name=data.full_name,
        role=data.role,
        password_hash=hash_password(uuid.uuid4().hex),  # Temporary password
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user
