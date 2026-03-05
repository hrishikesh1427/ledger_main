from pydantic import BaseModel


class SlackConnectRequest(BaseModel):
    code: str
    redirect_uri: str | None = None


class SlackChannelConfig(BaseModel):
    id: str
    name: str
    client_id: str | None = None


class SlackConfigUpdate(BaseModel):
    channels: list[SlackChannelConfig]
