"""Table des éléments bloqués par organisation (IP, carte, pays)."""

import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class BlocklistType(str, enum.Enum):
    """Le type d'élément bloqué."""
    IP = "IP"
    CARD = "CARD"
    COUNTRY = "COUNTRY"


class BlocklistEntry(Base):
    """Un élément de la liste de blocage d'une organisation."""

    __tablename__ = "blocklist_entries"

    __table_args__ = (
        UniqueConstraint(
            "organization_id", "entry_type", "value",
            name="uq_blocklist_org_type_value",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    organization_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"),
        index=True,
    )

    entry_type: Mapped[BlocklistType] = mapped_column(
        Enum(BlocklistType, native_enum=False, length=20)
    )

    value: Mapped[str] = mapped_column(String(255))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
