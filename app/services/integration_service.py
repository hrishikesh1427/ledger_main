import json
import uuid

from cryptography.fernet import Fernet
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.integration import Integration


def _get_fernet() -> Fernet:
    return Fernet(settings.field_encryption_key.encode())


def encrypt_credentials(credentials: dict) -> dict:
    f = _get_fernet()
    encrypted = f.encrypt(json.dumps(credentials).encode()).decode()
    return {"encrypted": encrypted}


def decrypt_credentials(credentials: dict | None) -> dict:
    if not credentials or "encrypted" not in credentials:
        return {}
    f = _get_fernet()
    decrypted = f.decrypt(credentials["encrypted"].encode()).decode()
    return json.loads(decrypted)


async def get_integration(
    db: AsyncSession, org_id: uuid.UUID, integration_id: uuid.UUID
) -> Integration:
    result = await db.execute(
        select(Integration).where(
            Integration.id == integration_id, Integration.org_id == org_id
        )
    )
    integration = result.scalar_one_or_none()
    if not integration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Integration not found"
        )
    return integration


async def list_integrations(db: AsyncSession, org_id: uuid.UUID) -> list[Integration]:
    result = await db.execute(
        select(Integration).where(Integration.org_id == org_id)
    )
    return list(result.scalars().all())


async def connect_slack(
    db: AsyncSession, org_id: uuid.UUID, oauth_response: dict
) -> Integration:
    team_id = oauth_response.get("team", {}).get("id")
    access_token = oauth_response.get("access_token")

    # Check if already connected
    result = await db.execute(
        select(Integration).where(
            Integration.org_id == org_id,
            Integration.provider == "slack",
            Integration.external_id == team_id,
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        existing.credentials = encrypt_credentials({"access_token": access_token})
        existing.status = "active"
        existing.error_message = None
        await db.commit()
        await db.refresh(existing)
        return existing

    integration = Integration(
        org_id=org_id,
        provider="slack",
        status="active",
        credentials=encrypt_credentials({"access_token": access_token}),
        config={"channels": []},
        external_id=team_id,
    )
    db.add(integration)
    await db.commit()
    await db.refresh(integration)
    return integration


async def connect_gmail(
    db: AsyncSession, org_id: uuid.UUID, oauth_response: dict
) -> Integration:
    access_token = oauth_response.get("access_token")
    refresh_token = oauth_response.get("refresh_token")

    # Get user email as external_id
    external_id = None
    try:
        import httpx

        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "https://www.googleapis.com/oauth2/v2/userinfo",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            if resp.status_code == 200:
                external_id = resp.json().get("email")
    except Exception:
        pass

    # Check if already connected
    result = await db.execute(
        select(Integration).where(
            Integration.org_id == org_id,
            Integration.provider == "gmail",
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        existing.credentials = encrypt_credentials({
            "access_token": access_token,
            "refresh_token": refresh_token,
        })
        existing.status = "active"
        existing.error_message = None
        if external_id:
            existing.external_id = external_id
        await db.commit()
        await db.refresh(existing)
        return existing

    integration = Integration(
        org_id=org_id,
        provider="gmail",
        status="active",
        credentials=encrypt_credentials({
            "access_token": access_token,
            "refresh_token": refresh_token,
        }),
        config={"labels": []},
        external_id=external_id,
    )
    db.add(integration)
    await db.commit()
    await db.refresh(integration)
    return integration


async def disconnect_integration(
    db: AsyncSession, org_id: uuid.UUID, integration_id: uuid.UUID
) -> None:
    integration = await get_integration(db, org_id, integration_id)
    integration.status = "disconnected"
    integration.credentials = None
    await db.commit()


async def update_config(
    db: AsyncSession, org_id: uuid.UUID, integration_id: uuid.UUID, config: dict
) -> Integration:
    integration = await get_integration(db, org_id, integration_id)
    integration.config = config
    await db.commit()
    await db.refresh(integration)
    return integration


async def trigger_sync(db: AsyncSession, org_id: uuid.UUID, integration_id: uuid.UUID) -> None:
    integration = await get_integration(db, org_id, integration_id)
    if integration.status != "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Integration is not active"
        )

    from app.worker.tasks.sync import periodic_sync

    periodic_sync.delay(str(org_id), str(integration_id))
