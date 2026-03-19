import logging
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.integrations.gmail.mcp_server import GmailMCPServer
from app.integrations.gmail.normalizer import normalize_gmail_message
from app.services.integration_service import (
    get_integration,
    decrypt_credentials,
    encrypt_credentials,
)

logger = logging.getLogger(__name__)


class GmailSync:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_server(
        self, org_id: uuid.UUID, integration_id: uuid.UUID
    ) -> tuple[GmailMCPServer, "Integration"]:
        from app.models.integration import Integration

        integration = await get_integration(self.db, org_id, integration_id)
        creds = decrypt_credentials(integration.credentials)
        server = GmailMCPServer(credentials=creds)
        return server, integration

    async def _persist_refreshed_token(
        self, server: GmailMCPServer, integration
    ) -> None:
        """Save refreshed credentials back to DB if Google auto-refreshed the token."""
        refreshed = server.get_refreshed_credentials()
        if refreshed:
            integration.credentials = encrypt_credentials(refreshed)
            await self.db.commit()

    async def sync_recent(self, org_id: uuid.UUID, integration_id: uuid.UUID):
        """Sync recent emails from all configured labels."""
        server, integration = await self._get_server(org_id, integration_id)

        label_mappings = integration.config or {}
        labels = label_mappings.get("labels", [])

        # Default to INBOX if no labels configured
        if not labels:
            labels = [{"id": "INBOX", "name": "Inbox"}]

        from app.ingestion.pipeline import IngestionPipeline

        pipeline = IngestionPipeline(self.db)

        for label_info in labels:
            label_id = label_info["id"]
            label_name = label_info.get("name", label_id)
            try:
                messages = await server.fetch_recent(label_id, limit=50)
                normalized = [
                    normalize_gmail_message(m, label_name=label_name) for m in messages
                ]
                await pipeline.process_documents(
                    org_id=str(org_id),
                    integration_id=str(integration_id),
                    documents=normalized,
                    client_id=label_info.get("client_id"),
                )
            except Exception:
                logger.exception(f"Error syncing Gmail label {label_id}")

        await self._persist_refreshed_token(server, integration)

    async def backfill(
        self, org_id: uuid.UUID, integration_id: uuid.UUID, label_id: str
    ):
        """Backfill all emails from a label."""
        server, integration = await self._get_server(org_id, integration_id)

        label_name = label_id
        config = integration.config or {}
        for lbl in config.get("labels", []):
            if lbl["id"] == label_id:
                label_name = lbl.get("name", label_id)
                break

        from app.ingestion.pipeline import IngestionPipeline

        pipeline = IngestionPipeline(self.db)

        page_token = None
        total = 0
        while True:
            kwargs = {"userId": "me", "labelIds": [label_id], "maxResults": 100}
            if page_token:
                kwargs["pageToken"] = page_token

            import asyncio

            resp = await asyncio.to_thread(
                lambda: server.service.users().messages().list(**kwargs).execute()
            )
            msg_ids = resp.get("messages", [])
            if not msg_ids:
                break

            # Fetch full messages
            messages = []
            for mid in msg_ids:
                msg = await asyncio.to_thread(server._get_message_sync, mid["id"])
                messages.append(msg)

            normalized = [
                normalize_gmail_message(m, label_name=label_name) for m in messages
            ]
            await pipeline.process_documents(
                org_id=str(org_id),
                integration_id=str(integration_id),
                documents=normalized,
            )
            total += len(messages)
            logger.info(f"Backfilled {total} emails from {label_name}")

            page_token = resp.get("nextPageToken")
            if not page_token:
                break

        await self._persist_refreshed_token(server, integration)
