import asyncio
import base64
import email.utils
from email.header import decode_header

from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

from app.config import settings
from app.integrations.base import BaseMCPServer


class GmailMCPServer(BaseMCPServer):
    def __init__(self, credentials: dict):
        creds = Credentials(
            token=credentials["access_token"],
            refresh_token=credentials.get("refresh_token"),
            token_uri="https://oauth2.googleapis.com/token",
            client_id=settings.google_client_id,
            client_secret=settings.google_client_secret,
        )
        self.service = build("gmail", "v1", credentials=creds)
        self._credentials = creds

    def _get_message_sync(self, msg_id: str) -> dict:
        msg = self.service.users().messages().get(
            userId="me", id=msg_id, format="full"
        ).execute()
        return self._parse_message(msg)

    def _list_messages_sync(self, label_id: str, limit: int = 50) -> list[dict]:
        resp = self.service.users().messages().list(
            userId="me", labelIds=[label_id], maxResults=limit
        ).execute()
        messages = resp.get("messages", [])
        return [self._get_message_sync(m["id"]) for m in messages]

    def _search_messages_sync(self, query: str, limit: int = 50) -> list[dict]:
        resp = self.service.users().messages().list(
            userId="me", q=query, maxResults=limit
        ).execute()
        messages = resp.get("messages", [])
        return [self._get_message_sync(m["id"]) for m in messages]

    def _list_labels_sync(self) -> list[dict]:
        resp = self.service.users().labels().list(userId="me").execute()
        labels = resp.get("labels", [])
        return [
            {
                "id": label["id"],
                "name": label["name"],
                "type": label.get("type", "user"),
            }
            for label in labels
        ]

    def _parse_message(self, msg: dict) -> dict:
        headers = {h["name"].lower(): h["value"] for h in msg["payload"].get("headers", [])}
        body = self._extract_body(msg["payload"])

        # Decode subject
        subject = headers.get("subject", "(no subject)")
        decoded_parts = decode_header(subject)
        subject = "".join(
            part.decode(enc or "utf-8") if isinstance(part, bytes) else part
            for part, enc in decoded_parts
        )

        # Parse date
        date_str = headers.get("date", "")
        parsed_date = email.utils.parsedate_to_datetime(date_str) if date_str else None

        return {
            "id": msg["id"],
            "thread_id": msg.get("threadId"),
            "subject": subject,
            "from": headers.get("from", ""),
            "to": headers.get("to", ""),
            "cc": headers.get("cc", ""),
            "date": parsed_date.isoformat() if parsed_date else "",
            "body": body,
            "label_ids": msg.get("labelIds", []),
            "snippet": msg.get("snippet", ""),
        }

    def _extract_body(self, payload: dict) -> str:
        """Extract plain text body from Gmail message payload."""
        if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
            return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")

        # Check parts recursively
        for part in payload.get("parts", []):
            if part.get("mimeType") == "text/plain" and part.get("body", {}).get("data"):
                return base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="replace")
            # Recurse into multipart
            if part.get("parts"):
                result = self._extract_body(part)
                if result:
                    return result

        return ""

    # Async wrappers around sync Gmail API calls
    async def fetch_recent(self, channel_id: str, limit: int = 100) -> list[dict]:
        return await asyncio.to_thread(self._list_messages_sync, channel_id, limit)

    async def search(self, query: str, **kwargs) -> list[dict]:
        return await asyncio.to_thread(self._search_messages_sync, query, kwargs.get("limit", 50))

    async def list_entities(self) -> list[dict]:
        return await asyncio.to_thread(self._list_labels_sync)

    def get_refreshed_credentials(self) -> dict | None:
        """Return refreshed token if it was auto-refreshed during API calls."""
        if self._credentials.token:
            return {
                "access_token": self._credentials.token,
                "refresh_token": self._credentials.refresh_token,
            }
        return None
