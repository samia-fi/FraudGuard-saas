"""Schémas de la notation d'une transaction (requête et réponse)."""

import ipaddress
import uuid
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.transaction import Decision

Nombre = Annotated[float, Field(allow_inf_nan=False)]

EXEMPLE_FEATURES = {
    "Time": 0,
    "V1": -1.3598, "V2": -0.0728, "V3": 2.5363, "V4": 1.3782,
    "V5": -0.3383, "V6": 0.4624, "V7": 0.2396, "V8": 0.0987,
    "V9": 0.3638, "V10": 0.0908, "V11": -0.5516, "V12": -0.6178,
    "V13": -0.9914, "V14": -0.3112, "V15": 1.4682, "V16": -0.4704,
    "V17": 0.2080, "V18": 0.0258, "V19": 0.4040, "V20": 0.2514,
    "V21": -0.0183, "V22": 0.2778, "V23": -0.1105, "V24": 0.0669,
    "V25": 0.1285, "V26": -0.1891, "V27": 0.1336, "V28": -0.0211,
    "Amount": 149.62,
}


class TransactionFeatures(BaseModel):
    """Les 30 variables (features) analysées par le modèle d'IA."""
    model_config = ConfigDict(extra="forbid")

    Time: Nombre = Field(ge=0, description="Secondes écoulées depuis la première transaction.")

    V1: Nombre
    V2: Nombre
    V3: Nombre
    V4: Nombre
    V5: Nombre
    V6: Nombre
    V7: Nombre
    V8: Nombre
    V9: Nombre
    V10: Nombre
    V11: Nombre
    V12: Nombre
    V13: Nombre
    V14: Nombre
    V15: Nombre
    V16: Nombre
    V17: Nombre
    V18: Nombre
    V19: Nombre
    V20: Nombre
    V21: Nombre
    V22: Nombre
    V23: Nombre
    V24: Nombre
    V25: Nombre
    V26: Nombre
    V27: Nombre
    V28: Nombre

    Amount: Nombre = Field(
        ge=0, le=1_000_000_000,
        description="Montant de la transaction (ex. 149.62).",
    )


class ScoreRequest(BaseModel):
    """Requête envoyée par le marchand pour faire noter une transaction."""
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{
                "external_id": "CMD-2026-0042",
                "ip_address": "41.250.10.5",
                "card_hash": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
                "country": "MA",
                "features": EXEMPLE_FEATURES,
            }]
        }
    )

    external_id: str = Field(
        min_length=1, max_length=100,
        description="Identifiant de la transaction côté marchand (ex. numéro de commande).",
    )

    ip_address: str | None = Field(
        default=None, description="Adresse IP du client (IPv4 ou IPv6), pour la liste de blocage.",
    )
    card_hash: str | None = Field(
        default=None, min_length=8, max_length=64,
        description="Hash de la carte bancaire (JAMAIS le numéro de carte en clair).",
    )
    country: str | None = Field(
        default=None, description="Code pays sur 2 lettres (ex. MA, FR).",
    )

    features: TransactionFeatures

    @field_validator("ip_address")
    @classmethod
    def verifier_ip(cls, valeur: str | None) -> str | None:
        """Vérifie que l'adresse IP est valide (IPv4 ou IPv6) et la normalise."""
        if valeur is None:
            return None
        try:
            return str(ipaddress.ip_address(valeur.strip()))
        except ValueError:
            raise ValueError("Adresse IP invalide.")

    @field_validator("country")
    @classmethod
    def verifier_pays(cls, valeur: str | None) -> str | None:
        """Vérifie que le pays est un code de 2 lettres et le met en MAJUSCULES."""
        if valeur is None:
            return None
        valeur = valeur.strip().upper()
        if len(valeur) != 2 or not valeur.isalpha():
            raise ValueError("Le pays doit être un code de 2 lettres (ex. MA, FR).")
        return valeur

    @field_validator("card_hash")
    @classmethod
    def verifier_carte(cls, valeur: str | None) -> str | None:
        """Refuse un numéro de carte envoyé EN CLAIR par erreur."""
        if valeur is None:
            return None
        valeur = valeur.strip().lower()
        if valeur.isdigit() and 12 <= len(valeur) <= 19:
            raise ValueError(
                "Envoyez un hash de la carte, jamais le numéro de carte en clair."
            )
        return valeur


class ScoreResponse(BaseModel):
    """Réponse de la route de notation : la décision prise par FraudGuard."""
    model_config = ConfigDict(from_attributes=True)

    transaction_id: uuid.UUID
    external_id: str
    decision: Decision
    fraud_score: float | None = Field(
        description="Probabilité de fraude entre 0 et 1 (null si refus par règle avant l'IA).",
    )
    reason: str = Field(description="Raison de la décision (ex. AI_SCORE, RULE_MAX_AMOUNT).")
    latency_ms: float = Field(description="Temps de traitement côté serveur, en millisecondes.")
