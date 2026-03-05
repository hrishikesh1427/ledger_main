import uuid
import re

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.jwt import create_token_pair, decode_token
from app.auth.passwords import hash_password, verify_password
from app.models.organization import Organization
from app.models.user import User
from app.schemas.auth import RegisterRequest, LoginRequest


def slugify(name: str) -> str:
    slug = re.sub(r"[^\w\s-]", "", name.lower())
    slug = re.sub(r"[\s_]+", "-", slug).strip("-")
    return slug


async def register(db: AsyncSession, data: RegisterRequest) -> dict:
    # Check if email exists
    existing = await db.execute(select(User).where(User.email == data.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    # Create org
    org = Organization(
        name=data.org_name,
        slug=slugify(data.org_name) + "-" + uuid.uuid4().hex[:6],
    )
    db.add(org)
    await db.flush()

    # Create user
    user = User(
        org_id=org.id,
        email=data.email,
        password_hash=hash_password(data.password),
        full_name=data.full_name,
        role="owner",
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    return create_token_pair(user.id, org.id)


async def login(db: AsyncSession, data: LoginRequest) -> dict:
    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()

    if not user or not user.password_hash or not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account disabled")

    return create_token_pair(user.id, user.org_id)


async def refresh_token(db: AsyncSession, refresh_token: str) -> dict:
    payload = decode_token(refresh_token)
    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
        )

    user = await db.get(User, uuid.UUID(payload["sub"]))
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive"
        )

    return create_token_pair(user.id, user.org_id)


async def google_login(db: AsyncSession, google_user: dict) -> dict:
    google_id = google_user["id"]
    email = google_user["email"]
    name = google_user.get("name", email.split("@")[0])

    # Check if user exists by google_id
    result = await db.execute(select(User).where(User.google_id == google_id))
    user = result.scalar_one_or_none()

    if user:
        return create_token_pair(user.id, user.org_id)

    # Check by email
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if user:
        # Link google account
        user.google_id = google_id
        user.avatar_url = google_user.get("picture")
        await db.commit()
        return create_token_pair(user.id, user.org_id)

    # New user — create org + user
    org = Organization(
        name=f"{name}'s Org",
        slug=slugify(name) + "-" + uuid.uuid4().hex[:6],
    )
    db.add(org)
    await db.flush()

    user = User(
        org_id=org.id,
        email=email,
        full_name=name,
        role="owner",
        google_id=google_id,
        avatar_url=google_user.get("picture"),
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    return create_token_pair(user.id, org.id)
