import pytest

from app.ingestion.chunker import chunk_text
from app.integrations.slack.normalizer import normalize_slack_message


def test_chunk_short_text():
    text = "This is a short message."
    chunks = chunk_text(text)
    assert len(chunks) == 1
    assert chunks[0] == text


def test_chunk_long_text():
    text = "Hello world. " * 200  # Long enough to need chunking
    chunks = chunk_text(text)
    assert len(chunks) > 1
    for chunk in chunks:
        assert len(chunk) <= 600  # Some tolerance for overlap


def test_normalize_slack_message():
    msg = {
        "ts": "1234567890.123456",
        "text": "Hello team, the project is on track",
        "user": "U12345",
        "channel": "C67890",
        "type": "message",
    }
    result = normalize_slack_message(msg, channel_name="general")

    assert result["source_type"] == "slack"
    assert "slack:" in result["source_id"]
    assert result["content_hash"]
    assert result["author"] == "U12345"
    assert result["channel"] == "general"
    assert result["message_ts"] is not None
    assert "Hello team" in result["content"]


def test_normalize_slack_message_no_channel():
    msg = {
        "ts": "1234567890.000",
        "text": "Test message",
        "channel": "C99999",
    }
    result = normalize_slack_message(msg)
    assert result["source_type"] == "slack"
    assert result["channel"] is None or result["channel"] == "C99999"
