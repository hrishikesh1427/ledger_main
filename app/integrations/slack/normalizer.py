import hashlib
from datetime import datetime, timezone


def normalize_slack_message(
    message: dict,
    channel_name: str | None = None,
) -> dict:
    """Convert a Slack message into the IngestedDocument format."""
    text = message.get("text", "")
    ts = message.get("ts", "")

    # Build content with context
    content = text
    if channel_name:
        content = f"[#{channel_name}] {content}"

    content_hash = hashlib.sha256(f"slack:{message.get('channel', '')}:{ts}".encode()).hexdigest()

    # Parse Slack timestamp to datetime
    message_ts = None
    if ts:
        try:
            message_ts = datetime.fromtimestamp(float(ts), tz=timezone.utc)
        except (ValueError, OSError):
            pass

    return {
        "source_type": "slack",
        "source_id": f"slack:{message.get('channel', '')}:{ts}",
        "title": f"Slack message in #{channel_name or 'unknown'}",
        "content": content,
        "content_hash": content_hash,
        "author": message.get("user"),
        "channel": channel_name or message.get("channel"),
        "message_ts": message_ts,
        "metadata_": {
            "thread_ts": message.get("thread_ts"),
            "permalink": message.get("permalink"),
            "subtype": message.get("type"),
        },
    }
