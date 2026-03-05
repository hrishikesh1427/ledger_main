from slack_sdk.web.async_client import AsyncWebClient

from app.integrations.base import BaseMCPServer


class SlackMCPServer(BaseMCPServer):
    def __init__(self, token: str):
        self.client = AsyncWebClient(token=token)

    async def fetch_recent(self, channel_id: str, limit: int = 100) -> list[dict]:
        resp = await self.client.conversations_history(channel=channel_id, limit=limit)
        messages = resp.get("messages", [])
        return [
            {
                "ts": m["ts"],
                "text": m.get("text", ""),
                "user": m.get("user"),
                "type": m.get("subtype", "message"),
                "thread_ts": m.get("thread_ts"),
                "channel": channel_id,
            }
            for m in messages
        ]

    async def search(self, query: str, **kwargs) -> list[dict]:
        resp = await self.client.search_messages(query=query, count=kwargs.get("limit", 50))
        matches = resp.get("messages", {}).get("matches", [])
        return [
            {
                "ts": m["ts"],
                "text": m.get("text", ""),
                "user": m.get("user"),
                "channel": m.get("channel", {}).get("id"),
                "permalink": m.get("permalink"),
            }
            for m in matches
        ]

    async def list_entities(self) -> list[dict]:
        channels = []
        cursor = None
        while True:
            resp = await self.client.conversations_list(
                types="public_channel,private_channel",
                limit=200,
                cursor=cursor,
            )
            for ch in resp.get("channels", []):
                channels.append({
                    "id": ch["id"],
                    "name": ch["name"],
                    "is_private": ch.get("is_private", False),
                    "num_members": ch.get("num_members", 0),
                })
            cursor = resp.get("response_metadata", {}).get("next_cursor")
            if not cursor:
                break
        return channels
