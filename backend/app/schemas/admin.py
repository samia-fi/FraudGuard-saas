"""Schémas de la vue Super-admin."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.models.organization import PlanType


class AdminOrganizationResponse(BaseModel):
    """Résumé d'une organisation cliente, vu par le Super-admin."""
    id: uuid.UUID
    name: str
    plan: PlanType = Field(description="Plan d'abonnement actuel : FREE ou PRO.")
    created_at: datetime
    users_count: int = Field(description="Nombre d'utilisateurs de l'organisation.")
    transactions_30d: int = Field(description="Transactions notées sur les 30 derniers jours.")


class PlanUpdate(BaseModel):
    """Données pour changer le plan d'une organisation."""
    plan: PlanType = Field(description="Nouveau plan : FREE ou PRO.")
