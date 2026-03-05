import asyncio
import logging
import uuid

from app.worker.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="app.worker.tasks.sync.periodic_sync", queue="sync")
def periodic_sync(org_id: str, integration_id: str):
    """Sync recent messages for a single integration."""
    asyncio.run(_periodic_sync(org_id, integration_id))


async def _periodic_sync(org_id: str, integration_id: str):
    from app.db.session import SessionFactory
    from app.integrations.slack.sync import SlackSync

    async with SessionFactory() as db:
        sync = SlackSync(db)
        await sync.sync_recent(uuid.UUID(org_id), uuid.UUID(integration_id))


@celery_app.task(name="app.worker.tasks.sync.sync_all_active", queue="sync")
def sync_all_active():
    """Sync all active integrations (called by beat schedule)."""
    asyncio.run(_sync_all_active())


async def _sync_all_active():
    from sqlalchemy import select

    from app.db.session import SessionFactory
    from app.models.integration import Integration

    async with SessionFactory() as db:
        result = await db.execute(
            select(Integration).where(Integration.status == "active")
        )
        integrations = result.scalars().all()

        for integration in integrations:
            periodic_sync.delay(str(integration.org_id), str(integration.id))
