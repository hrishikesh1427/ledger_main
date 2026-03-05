import uuid
from datetime import datetime

from pydantic import BaseModel


class IntegrationResponse(BaseModel):
    id: uuid.UUID
    org_id: uuid.UUID
    provider: str
    status: str
    config: dict | None = None
    external_id: str | None = None
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class IntegrationAuthURL(BaseModel):
    url: str
    state: str
