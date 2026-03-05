import httpx

from app.config import settings

SLACK_AUTH_URL = "https://slack.com/oauth/v2/authorize"
SLACK_TOKEN_URL = "https://slack.com/api/oauth.v2.access"

SLACK_SCOPES = [
    "channels:history",
    "channels:read",
    "groups:history",
    "groups:read",
    "search:read",
    "users:read",
    "users:read.email",
]


def get_slack_auth_url(state: str) -> str:
    params = {
        "client_id": settings.slack_client_id,
        "redirect_uri": settings.slack_redirect_uri,
        "scope": ",".join(SLACK_SCOPES),
        "state": state,
    }
    query = "&".join(f"{k}={v}" for k, v in params.items())
    return f"{SLACK_AUTH_URL}?{query}"


async def exchange_slack_code(code: str) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            SLACK_TOKEN_URL,
            data={
                "code": code,
                "client_id": settings.slack_client_id,
                "client_secret": settings.slack_client_secret,
                "redirect_uri": settings.slack_redirect_uri,
            },
        )
        resp.raise_for_status()
        data = resp.json()
        if not data.get("ok"):
            raise ValueError(f"Slack OAuth error: {data.get('error')}")
        return data
