from app.integrations.slack.normalizer import normalize_slack_message
from app.integrations.gmail.normalizer import normalize_gmail_message

NORMALIZERS = {
    "slack": normalize_slack_message,
    "gmail": normalize_gmail_message,
}


def normalize_message(source_type: str, raw_message: dict, **kwargs) -> dict:
    normalizer = NORMALIZERS.get(source_type)
    if not normalizer:
        raise ValueError(f"No normalizer for source type: {source_type}")
    return normalizer(raw_message, **kwargs)
