"""Schémas des clés d'API."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ApiKeyCreate(BaseModel):
    """Données pour créer une nouvelle clé d'API."""
    name: str = Field(
        min_length=1, max_length=100,
        description="Nom de la clé, pour la reconnaître (ex. 'Boutique production').",
        examples=["Boutique production"],
    )


class ApiKeyResponse(BaseModel):
    """Description d'une clé d'API existante (utilisée pour la liste des clés)."""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    prefix: str
    is_active: bool
    last_used_at: datetime | None
    created_at: datetime


class ApiKeyCreatedResponse(ApiKeyResponse):
    """Réponse à la CRÉATION d'une clé : elle ajoute la clé complète."""
    api_key: str = Field(
        description="Clé d'API complète. Affichée UNE SEULE FOIS : copiez-la maintenant.",
        examples=["fg_live_Xk3J9aB2..."],
    )
