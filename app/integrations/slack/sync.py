import logging
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.integrations.slack.mcp_server import SlackMCPServer
from app.integrations.slack.normalizer import normalize_slack_message
from app.services.integration_service import get_integration, decrypt_credentials

logger = logging.getLogger(__name__)


class SlackSync:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_server(self, org_id: uuid.UUID, integration_id: uuid.UUID) -> SlackMCPServer:
        integration = await get_integration(self.db, org_id, integration_id)
        creds = decrypt_credentials(integration.credentials)
        return SlackMCPServer(token=creds["access_token"])

    async def sync_recent(self, org_id: uuid.UUID, integration_id: uuid.UUID):
        """Sync recent messages from all configured channels."""
        integration = await get_integration(self.db, org_id, integration_id)
        server = await self._get_server(org_id, integration_id)

        channel_mappings = integration.config or {}
        channels = channel_mappings.get("channels", [])

        from app.ingestion.pipeline import IngestionPipeline

        pipeline = IngestionPipeline(self.db)

        for channel_info in channels:
            channel_id = channel_info["id"]
            channel_name = channel_info.get("name", channel_id)
            try:
                messages = await server.fetch_recent(channel_id, limit=50)
                normalized = [
                    normalize_slack_message(m, channel_name=channel_name) for m in messages
                ]
                await pipeline.process_documents(
                    org_id=str(org_id),
                    integration_id=str(integration_id),
                    documents=normalized,
                    client_id=channel_info.get("client_id"),
                )
            except Exception:
                logger.exception(f"Error syncing channel {channel_id}")

    async def backfill(
        self, org_id: uuid.UUID, integration_id: uuid.UUID, channel_id: str
    ):
        """Backfill all messages from a channel."""
        integration = await get_integration(self.db, org_id, integration_id)
        server = await self._get_server(org_id, integration_id)

        channel_name = channel_id
        config = integration.config or {}
        for ch in config.get("channels", []):
            if ch["id"] == channel_id:
                channel_name = ch.get("name", channel_id)
                break

        from app.ingestion.pipeline import IngestionPipeline

        pipeline = IngestionPipeline(self.db)

        cursor = None
        total = 0
        while True:
            kwargs = {"channel": channel_id, "limit": 200}
            if cursor:
                kwargs["cursor"] = cursor

            resp = await server.client.conversations_history(**kwargs)
            messages = resp.get("messages", [])
            if not messages:
                break

            normalized = [
                normalize_slack_message(
                    {**m, "channel": channel_id}, channel_name=channel_name
                )
                for m in messages
            ]
            await pipeline.process_documents(
                org_id=str(org_id),
                integration_id=str(integration_id),
                documents=normalized,
            )
            total += len(messages)
            logger.info(f"Backfilled {total} messages from {channel_name}")

            if not resp.get("has_more"):
                break
            cursor = resp.get("response_metadata", {}).get("next_cursor")
