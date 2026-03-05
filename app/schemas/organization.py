import uuid
from datetime import datetime

from pydantic import BaseModel


class OrgResponse(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    plan: str
    created_at: datetime

    model_config = {"from_attributes": True}


class OrgUpdate(BaseModel):
    name: str | None = None
    slug: str | None = None


class InviteMemberRequest(BaseModel):
    email: str
    full_name: str
    role: str = "member"
