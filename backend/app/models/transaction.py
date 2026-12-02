"""Table des transactions notées, avec score, décision et latence."""

import enum
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Index, Numeric, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Decision(str, enum.Enum):
    """La décision rendue pour une transaction."""
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    MANUAL_REVIEW = "MANUAL_REVIEW"


class Transaction(Base):
    """Une transaction notée par FraudGuard."""

    __tablename__ = "transactions"

    __table_args__ = (
        Index("ix_transactions_org_created", "organization_id", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    organization_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"),
        index=True,
    )

    external_id: Mapped[str] = mapped_column(String(100), index=True)

    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))

    features: Mapped[dict] = mapped_column(JSONB)

    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
    card_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    country: Mapped[str | None] = mapped_column(String(2), nullable=True)

    fraud_score: Mapped[float | None] = mapped_column(Float, nullable=True)

    decision: Mapped[Decision] = mapped_column(
        Enum(Decision, native_enum=False, length=20)
    )

    decision_reason: Mapped[str] = mapped_column(String(50))

    latency_ms: Mapped[float] = mapped_column(Float)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
