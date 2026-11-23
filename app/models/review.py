"""Table de la file de revue manuelle et des verdicts des analystes."""

import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Index, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ReviewStatus(str, enum.Enum):
    """État d'une revue : PENDING = à traiter, DONE = tranchée."""
    PENDING = "PENDING"
    DONE = "DONE"


class ReviewVerdict(str, enum.Enum):
    """Verdict de l'analyste : LEGITIMATE = transaction saine, FRAUD = fraude."""
    LEGITIMATE = "LEGITIMATE"
    FRAUD = "FRAUD"


class Review(Base):
    """La revue manuelle d'une transaction."""

    __tablename__ = "reviews"

    __table_args__ = (
        Index("ix_reviews_org_status", "organization_id", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    transaction_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("transactions.id", ondelete="CASCADE"),
        unique=True,
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"),
        index=True,
    )

    status: Mapped[ReviewStatus] = mapped_column(
        Enum(ReviewStatus, native_enum=False, length=20),
        default=ReviewStatus.PENDING,
    )

    verdict: Mapped[ReviewVerdict | None] = mapped_column(
        Enum(ReviewVerdict, native_enum=False, length=20),
        nullable=True,
    )

    comment: Mapped[str | None] = mapped_column(Text, nullable=True)

    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
