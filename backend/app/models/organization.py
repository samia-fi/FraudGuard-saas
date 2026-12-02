"""Table des organisations clientes et de leur plan d'abonnement."""

import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class PlanType(str, enum.Enum):
    """Les plans d'abonnement possibles d'une organisation."""
    FREE = "FREE"
    PRO = "PRO"


class Organization(Base):
    """Une entreprise cliente de FraudGuard."""

    __tablename__ = "organizations"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    name: Mapped[str] = mapped_column(String(255))

    plan: Mapped[PlanType] = mapped_column(
        Enum(PlanType, native_enum=False, length=20),
        default=PlanType.FREE,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
