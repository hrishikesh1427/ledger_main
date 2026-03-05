import asyncio
import logging

from app.worker.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="app.worker.tasks.ingestion.process_raw_messages", queue="ingestion")
def process_raw_messages(org_id: str, integration_id: str, messages: list[dict]):
    """Process raw messages through the ingestion pipeline."""
    asyncio.run(_process_raw_messages(org_id, integration_id, messages))


async def _process_raw_messages(org_id: str, integration_id: str, messages: list[dict]):
    from app.db.session import SessionFactory
    from app.ingestion.pipeline import IngestionPipeline

    async with SessionFactory() as db:
        pipeline = IngestionPipeline(db)
        await pipeline.process_messages(org_id, integration_id, messages)


@celery_app.task(name="app.worker.tasks.ingestion.backfill_channel", queue="ingestion")
def backfill_channel(org_id: str, integration_id: str, channel_id: str):
    """Backfill all messages from a Slack channel."""
    asyncio.run(_backfill_channel(org_id, integration_id, channel_id))


async def _backfill_channel(org_id: str, integration_id: str, channel_id: str):
    import uuid

    from app.db.session import SessionFactory
    from app.integrations.slack.sync import SlackSync

    async with SessionFactory() as db:
        sync = SlackSync(db)
        await sync.backfill(uuid.UUID(org_id), uuid.UUID(integration_id), channel_id)
