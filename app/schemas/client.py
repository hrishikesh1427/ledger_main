import uuid
from datetime import datetime

from pydantic import BaseModel


class ClientCreate(BaseModel):
    name: str
    status: str = "active"
    primary_contact: str | None = None
    contact_email: str | None = None
    description: str | None = None
    metadata: dict | None = None
    channel_mappings: dict | None = None


class ClientUpdate(BaseModel):
    name: str | None = None
    status: str | None = None
    primary_contact: str | None = None
    contact_email: str | None = None
    description: str | None = None
    metadata: dict | None = None
    channel_mappings: dict | None = None


class ClientResponse(BaseModel):
    id: uuid.UUID
    org_id: uuid.UUID
    name: str
    status: str
    primary_contact: str | None = None
    contact_email: str | None = None
    description: str | None = None
    channel_mappings: dict | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CommitmentResponse(BaseModel):
    id: uuid.UUID
    client_id: uuid.UUID
    title: str
    description: str | None = None
    status: str
    due_date: datetime | None = None
    source: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class HealthScoreResponse(BaseModel):
    id: uuid.UUID
    client_id: uuid.UUID
    score: float
    category: str
    explanation: str | None = None
    scored_at: datetime

    model_config = {"from_attributes": True}
