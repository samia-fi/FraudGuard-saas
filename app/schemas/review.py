"""Schémas de la file de revue manuelle."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.review import ReviewStatus, ReviewVerdict


class ReviewResponse(BaseModel):
    """Un dossier de revue : ce que l'analyste voit pour prendre sa décision."""
    model_config = ConfigDict(from_attributes=True)

    review_id: uuid.UUID = Field(description="Identifiant de la revue (à utiliser pour trancher).")
    status: ReviewStatus = Field(description="PENDING = à traiter, DONE = déjà tranchée.")
    created_at: datetime = Field(description="Date d'entrée dans la file.")

    transaction_id: uuid.UUID
    external_id: str = Field(description="Identifiant de la transaction côté marchand.")
    amount: float = Field(description="Montant de la transaction.")
    fraud_score: float | None = Field(description="Probabilité de fraude estimée par l'IA (0 à 1).")
    decision_reason: str = Field(description="Pourquoi la transaction est en revue (ex. AI_SCORE).")
    ip_address: str | None
    card_hash: str | None
    country: str | None

    verdict: ReviewVerdict | None = Field(default=None, description="LEGITIMATE ou FRAUD.")
    comment: str | None = Field(default=None, description="Commentaire de l'analyste.")
    reviewed_by: uuid.UUID | None = Field(default=None, description="Identifiant de l'analyste.")
    reviewed_at: datetime | None = Field(default=None, description="Date de la décision.")


class ReviewListResponse(BaseModel):
    """Liste paginée de dossiers de revue."""
    items: list[ReviewResponse]
    total: int
    limit: int
    offset: int


class ReviewDecision(BaseModel):
    """Données envoyées par l'analyste pour trancher une revue."""
    verdict: ReviewVerdict = Field(
        description="LEGITIMATE (transaction saine) ou FRAUD (fraude confirmée).",
    )
    comment: str | None = Field(
        default=None, max_length=1000,
        description="Commentaire justifiant la décision (recommandé).",
        examples=["Client habituel, adresse de livraison connue."],
    )

    @field_validator("comment")
    @classmethod
    def nettoyer_commentaire(cls, valeur: str | None) -> str | None:
        """Supprime les espaces inutiles ; un commentaire vide devient "pas de commentaire"."""
        if valeur is None:
            return None
        valeur = valeur.strip()
        return valeur or None
