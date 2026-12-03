"""Schémas de lecture des transactions d'une organisation."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.transaction import Decision


class TransactionListItem(BaseModel):
    """Champs nécessaires à l'affichage d'une transaction dans le tableau de bord."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    external_id: str
    amount: float
    decision: Decision
    fraud_score: float | None
    decision_reason: str
    created_at: datetime


class TransactionListResponse(BaseModel):
    """Page de transactions appartenant à une organisation."""

    items: list[TransactionListItem]
    total: int
    limit: int
    offset: int
