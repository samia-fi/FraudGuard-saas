"""Calcul des statistiques du tableau de bord (volumes, taux de refus, latences p50 et p95)."""

import uuid
from datetime import datetime, timedelta, timezone

import redis.asyncio as redis
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Decision, PlanType, Review, ReviewStatus, ReviewVerdict, Transaction
from app.schemas.dashboard import DailyTransactionCount, DashboardResponse, QuotaInfo
from app.services.rate_limit_service import get_daily_limit, get_usage_today


async def get_dashboard(
    db: AsyncSession,
    r: redis.Redis,
    organization_id: uuid.UUID,
    plan: PlanType,
    days: int = 7,
) -> DashboardResponse:
    """Construit le tableau de bord d'une organisation sur les "days" derniers jours."""
    maintenant = datetime.now(timezone.utc)
    debut = maintenant - timedelta(days=days)

    resultat = await db.execute(
        select(
            func.count().label("total"),
            func.count().filter(Transaction.decision == Decision.ACCEPTED).label("acceptees"),
            func.count().filter(Transaction.decision == Decision.REJECTED).label("refusees"),
            func.count().filter(Transaction.decision == Decision.MANUAL_REVIEW).label("en_revue"),
            func.coalesce(
                func.sum(Transaction.amount).filter(Transaction.decision == Decision.REJECTED), 0
            ).label("montant_refuse"),
            func.percentile_cont(0.5).within_group(Transaction.latency_ms).label("p50"),
            func.percentile_cont(0.95).within_group(Transaction.latency_ms).label("p95"),
        ).where(
            Transaction.organization_id == organization_id,
            Transaction.created_at >= debut,
        )
    )
    stats = resultat.one()

    resultat = await db.execute(
        select(
            func.date(func.timezone("UTC", Transaction.created_at)).label("jour"),
            func.count().label("total"),
        )
        .where(
            Transaction.organization_id == organization_id,
            Transaction.created_at >= debut,
            Transaction.created_at <= maintenant,
        )
        .group_by("jour")
        .order_by("jour")
    )
    comptes_par_jour = {ligne.jour: ligne.total for ligne in resultat}
    jours = []
    jour = debut.date()
    while jour <= maintenant.date():
        jours.append(
            DailyTransactionCount(
                date=jour,
                transaction_count=comptes_par_jour.get(jour, 0),
            )
        )
        jour += timedelta(days=1)

    resultat = await db.execute(
        select(func.coalesce(func.sum(Transaction.amount), 0))
        .join(Review, Review.transaction_id == Transaction.id)
        .where(
            Transaction.organization_id == organization_id,
            Review.organization_id == organization_id,
            Review.verdict == ReviewVerdict.FRAUD,
            Transaction.created_at >= debut,
        )
    )
    montant_fraudes_revue = resultat.scalar_one()

    resultat = await db.execute(
        select(func.count()).where(
            Review.organization_id == organization_id,
            Review.status == ReviewStatus.PENDING,
        )
    )
    revues_en_attente = resultat.scalar_one()

    utilise_aujourdhui = await get_usage_today(r, organization_id)
    limite_journaliere = get_daily_limit(plan)

    total = stats.total
    return DashboardResponse(
        period_days=days,
        period_start=debut,
        period_end=maintenant,
        total_transactions=total,
        accepted_count=stats.acceptees,
        rejected_count=stats.refusees,
        manual_review_count=stats.en_revue,
        rejection_rate=round(stats.refusees / total, 4) if total else 0.0,
        estimated_fraud_avoided=round(float(stats.montant_refuse) + float(montant_fraudes_revue), 2),
        latency_p50_ms=round(float(stats.p50), 2) if stats.p50 is not None else None,
        latency_p95_ms=round(float(stats.p95), 2) if stats.p95 is not None else None,
        pending_reviews=revues_en_attente,
        daily_transactions=jours,
        quota=QuotaInfo(
            plan=plan,
            daily_limit=limite_journaliere,
            used_today=utilise_aujourdhui,
            remaining=max(0, limite_journaliere - utilise_aujourdhui),
            usage_percentage=round(min(100, utilise_aujourdhui / limite_journaliere * 100), 2),
            reset_at=(maintenant + timedelta(days=1)).replace(
                hour=0, minute=0, second=0, microsecond=0
            ),
        ),
    )
