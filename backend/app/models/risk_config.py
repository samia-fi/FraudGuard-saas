"""Table de configuration du risque d'une organisation : seuils, coûts et webhook."""

import secrets
import uuid
from decimal import Decimal

from sqlalchemy import ForeignKey, Float, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.config import settings
from app.database import Base


def generer_secret_webhook() -> str:
    """Génère un secret aléatoire de 64 caractères pour signer les webhooks."""
    return secrets.token_hex(32)


class RiskConfig(Base):
    """La configuration de détection de fraude d'une organisation."""

    __tablename__ = "risk_configs"

    organization_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"),
        primary_key=True,
    )

    max_amount: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)

    review_threshold: Mapped[float] = mapped_column(
        Float, default=settings.FREE_REVIEW_THRESHOLD
    )
    reject_threshold: Mapped[float] = mapped_column(
        Float, default=settings.FREE_REJECT_THRESHOLD
    )

    review_cost: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("5.00"))

    false_reject_loss_ratio: Mapped[float] = mapped_column(Float, default=0.10)

    webhook_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    webhook_secret: Mapped[str] = mapped_column(
        String(64), default=generer_secret_webhook
    )
