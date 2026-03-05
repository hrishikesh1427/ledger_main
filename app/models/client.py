import uuid
from sqlalchemy import JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, OrgScopedMixin


class Client(Base, OrgScopedMixin):
    __tablename__ = "clients"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="active", nullable=False)
    primary_contact: Mapped[str | None] = mapped_column(String(255), nullable=True)
    contact_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    metadata_: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)
    channel_mappings: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship(back_populates="clients")
    commitments: Mapped[list["Commitment"]] = relationship(
        back_populates="client", lazy="selectin"
    )
    health_scores: Mapped[list["HealthScore"]] = relationship(
        back_populates="client", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Client {self.name}>"
