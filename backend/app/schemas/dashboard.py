"""Schémas du tableau de bord."""

from datetime import date as Date, datetime

from pydantic import BaseModel, Field

from app.models.organization import PlanType


class QuotaInfo(BaseModel):
    """Consommation du quota journalier de l'organisation."""
    plan: PlanType = Field(description="Plan d'abonnement : FREE ou PRO.")
    daily_limit: int = Field(description="Nombre maximal de transactions par jour.")
    used_today: int = Field(description="Transactions déjà notées aujourd'hui.")
    remaining: int = Field(description="Transactions restantes aujourd'hui.")
    usage_percentage: float = Field(description="Pourcentage du quota utilisé (0 à 100).")
    reset_at: datetime = Field(description="Prochaine remise à zéro du quota, à minuit UTC.")


class DailyTransactionCount(BaseModel):
    """Nombre de transactions enregistrées pour une date UTC."""
    date: Date = Field(description="Date UTC de l'agrégation journalière.")
    transaction_count: int = Field(description="Nombre de transactions ce jour-là.")


class DashboardResponse(BaseModel):
    """Les statistiques d'activité d'une organisation sur une période donnée."""
    period_days: int = Field(description="Nombre de jours analysés (ex. 7).")
    period_start: datetime = Field(description="Début de la période.")
    period_end: datetime = Field(description="Fin de la période (maintenant).")

    total_transactions: int = Field(description="Nombre total de transactions notées sur la période.")
    accepted_count: int = Field(description="Transactions acceptées.")
    rejected_count: int = Field(description="Transactions refusées.")
    manual_review_count: int = Field(description="Transactions envoyées en revue manuelle.")

    rejection_rate: float = Field(description="Taux de refus entre 0 et 1 (0.04 = 4 %).")

    estimated_fraud_avoided: float = Field(
        description="Montant estimé de la fraude évitée sur la période.",
    )

    latency_p50_ms: float | None = Field(description="Latence médiane (p50) en millisecondes.")
    latency_p95_ms: float | None = Field(description="Latence p95 en millisecondes.")

    pending_reviews: int = Field(description="Revues manuelles en attente de décision (à ce jour).")
    daily_transactions: list[DailyTransactionCount] = Field(
        description="Nombre de transactions par date UTC sur la période sélectionnée."
    )
    quota: QuotaInfo
