import uuid
from datetime import datetime

from pydantic import BaseModel


class QueryRequest(BaseModel):
    question: str
    client_id: uuid.UUID | None = None


class QueryResponse(BaseModel):
    id: uuid.UUID
    question: str
    answer: str | None = None
    sources: list | None = None
    status: str
    client_id: uuid.UUID | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class FeedbackRequest(BaseModel):
    rating: int
    text: str | None = None
