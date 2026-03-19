from pydantic import BaseModel


class GmailConnectRequest(BaseModel):
    code: str
    redirect_uri: str | None = None


class GmailLabelConfig(BaseModel):
    id: str
    name: str
    client_id: str | None = None


class GmailConfigUpdate(BaseModel):
    labels: list[GmailLabelConfig]
