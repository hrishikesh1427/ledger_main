import hashlib
from datetime import datetime, timezone


def normalize_gmail_message(
    message: dict,
    label_name: str | None = None,
) -> dict:
    """Convert a Gmail message into the IngestedDocument format."""
    subject = message.get("subject", "(no subject)")
    body = message.get("body", "")
    from_addr = message.get("from", "")

    # Build content with context
    content = f"Subject: {subject}\nFrom: {from_addr}\n\n{body}"
    if label_name:
        content = f"[Gmail - {label_name}] {content}"

    content_hash = hashlib.sha256(f"gmail:{message.get('id', '')}".encode()).hexdigest()

    # Parse date
    message_ts = None
    date_str = message.get("date", "")
    if date_str:
        try:
            message_ts = datetime.fromisoformat(date_str)
            if message_ts.tzinfo is None:
                message_ts = message_ts.replace(tzinfo=timezone.utc)
        except (ValueError, OSError):
            pass

    return {
        "source_type": "gmail",
        "source_id": f"gmail:{message.get('id', '')}",
        "title": subject,
        "content": content,
        "content_hash": content_hash,
        "author": from_addr,
        "channel": label_name or "inbox",
        "message_ts": message_ts,
        "metadata_": {
            "to": message.get("to"),
            "cc": message.get("cc"),
            "thread_id": message.get("thread_id"),
            "label_ids": message.get("label_ids", []),
            "snippet": message.get("snippet"),
        },
    }
