"""Schémas de la configuration de risque, de la liste de blocage et du recalcul des seuils."""

import ipaddress
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    TypeAdapter,
    model_validator,
)

from app.models.blocklist import BlocklistType


def _verifier_url_webhook(url: str) -> str:
    """Vérifie que l'URL du webhook est une adresse web valide (http ou https)."""
    return str(TypeAdapter(HttpUrl).validate_python(url))


Seuil = Annotated[float, Field(gt=0, le=1)]
UrlWebhook = Annotated[str, Field(max_length=500), AfterValidator(_verifier_url_webhook)]


class RiskConfigResponse(BaseModel):
    """La configuration de risque actuelle d'une organisation."""
    model_config = ConfigDict(from_attributes=True)

    max_amount: float | None
    review_threshold: float
    reject_threshold: float
    review_cost: float
    false_reject_loss_ratio: float
    webhook_url: str | None
    webhook_secret: str


class RiskConfigUpdate(BaseModel):
    """Données pour modifier la configuration de risque (mise à jour PARTIELLE)."""
    max_amount: Decimal | None = Field(
        default=None, gt=0, max_digits=12, decimal_places=2,
        description="Montant maximal autorisé ; au-dessus, la transaction est refusée. null = pas de limite.",
        examples=[5000],
    )
    review_threshold: Seuil | None = Field(
        default=None,
        description="Seuil de revue manuelle (0 à 1). Un score supérieur ou égal déclenche une revue.",
        examples=[0.30],
    )
    reject_threshold: Seuil | None = Field(
        default=None,
        description="Seuil de refus (0 à 1). Un score supérieur ou égal déclenche un refus. Doit être > seuil de revue.",
        examples=[0.80],
    )
    review_cost: Decimal | None = Field(
        default=None, ge=0, max_digits=10, decimal_places=2,
        description="Forfait d'une revue manuelle (coût d'un analyste par dossier).",
        examples=[5.00],
    )
    false_reject_loss_ratio: float | None = Field(
        default=None, ge=0, le=1,
        description="Part du montant perdue en cas de refus à tort (0.10 = 10 %).",
        examples=[0.10],
    )
    webhook_url: UrlWebhook | None = Field(
        default=None,
        description="URL qui recevra les webhooks de décision de revue (plan Pro).",
        examples=["https://boutique-atlas.ma/hooks/fraudguard"],
    )

    @model_validator(mode="after")
    def verifier_coherence_seuils(self) -> "RiskConfigUpdate":
        """Vérifie que le seuil de refus est strictement supérieur au seuil de revue."""
        if (
            self.review_threshold is not None
            and self.reject_threshold is not None
            and self.reject_threshold <= self.review_threshold
        ):
            raise ValueError(
                "Le seuil de refus doit être strictement supérieur au seuil de revue."
            )
        return self


class BlocklistEntryCreate(BaseModel):
    """Données pour ajouter un élément à la liste de blocage."""
    entry_type: BlocklistType = Field(description="Type d'élément : IP, CARD ou COUNTRY.")
    value: str = Field(
        min_length=1, max_length=255,
        description="Valeur à bloquer : une IP, un hash de carte ou un code pays.",
        examples=["41.250.10.5"],
    )

    @model_validator(mode="after")
    def normaliser_valeur(self) -> "BlocklistEntryCreate":
        """Vérifie et normalise la valeur selon son type."""
        valeur = self.value.strip()

        if self.entry_type == BlocklistType.IP:
            try:
                valeur = str(ipaddress.ip_address(valeur))
            except ValueError:
                raise ValueError("Adresse IP invalide.")

        elif self.entry_type == BlocklistType.COUNTRY:
            valeur = valeur.upper()
            if len(valeur) != 2 or not valeur.isalpha():
                raise ValueError("Le pays doit être un code de 2 lettres (ex. KP).")

        elif self.entry_type == BlocklistType.CARD:
            valeur = valeur.lower()
            if valeur.isdigit() and 12 <= len(valeur) <= 19:
                raise ValueError(
                    "Envoyez un hash de la carte, jamais le numéro de carte en clair."
                )

        self.value = valeur
        return self


class BlocklistEntryResponse(BaseModel):
    """Un élément de la liste de blocage, tel que renvoyé par l'API."""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    entry_type: BlocklistType
    value: str
    created_at: datetime


class ThresholdRecomputeRequest(BaseModel):
    """Demande de recalcul des seuils optimaux."""
    apply: bool = Field(
        default=False,
        description="false = simple simulation ; true = enregistrer les nouveaux seuils.",
    )


class ThresholdRecomputeResponse(BaseModel):
    """Résultat du recalcul des seuils."""
    review_threshold: float = Field(description="Seuil de revue optimal trouvé.")
    reject_threshold: float = Field(description="Seuil de refus optimal trouvé.")
    current_cost: float = Field(description="Coût total estimé avec les seuils ACTUELS.")
    optimal_cost: float = Field(description="Coût total estimé avec les seuils OPTIMAUX.")
    samples_used: int = Field(description="Nombre de transactions tranchées utilisées pour le calcul.")
    applied: bool = Field(description="True si les nouveaux seuils ont été enregistrés.")
    message: str = Field(description="Explication lisible du résultat (ex. historique insuffisant).")
