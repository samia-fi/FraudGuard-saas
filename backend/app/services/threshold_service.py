"""Calcul des seuils de revue et de refus qui minimisent le coût total du marchand."""

import uuid
from typing import NamedTuple

import redis.asyncio as redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import Review, ReviewStatus, ReviewVerdict, RiskConfig, Transaction
from app.schemas.risk_config import ThresholdRecomputeResponse
from app.services.rules_service import invalidate_risk_cache

MIN_SAMPLES = 50
MIN_FRAUDS = 5
MAX_SAMPLES = 50_000
N_BUCKETS = 100


class Sample(NamedTuple):
    """Un dossier tranché : tout ce qu'il faut pour rejouer la décision."""
    score: float
    amount: float
    is_fraud: bool


def compute_cost(
    samples: list[Sample],
    review_threshold: float,
    reject_threshold: float,
    review_cost: float,
    loss_ratio: float,
) -> float:
    """Calcule le coût total qu'auraient eu ces seuils sur l'historique."""
    total = 0.0
    for s in samples:
        if s.score >= reject_threshold:
            if not s.is_fraud:
                total += loss_ratio * s.amount
        elif s.score >= review_threshold:
            total += review_cost
        elif s.is_fraud:
            total += s.amount
    return total


def find_optimal_thresholds(
    samples: list[Sample],
    review_cost: float,
    loss_ratio: float,
) -> tuple[float, float]:
    """Cherche le couple (seuil de revue, seuil de refus) de coût minimal."""
    fraud_amount = [0.0] * N_BUCKETS
    legit_loss = [0.0] * N_BUCKETS
    count = [0] * N_BUCKETS

    for s in samples:
        case = min(int(s.score * N_BUCKETS), N_BUCKETS - 1)
        count[case] += 1
        if s.is_fraud:
            fraud_amount[case] += s.amount
        else:
            legit_loss[case] += loss_ratio * s.amount

    cumul_fraude = [0.0] * (N_BUCKETS + 1)
    cumul_perte = [0.0] * (N_BUCKETS + 1)
    cumul_nb = [0] * (N_BUCKETS + 1)
    for k in range(N_BUCKETS):
        cumul_fraude[k + 1] = cumul_fraude[k] + fraud_amount[k]
        cumul_perte[k + 1] = cumul_perte[k] + legit_loss[k]
        cumul_nb[k + 1] = cumul_nb[k] + count[k]

    meilleur_cout = None
    meilleur_couple = (1, 2)

    for i in range(1, N_BUCKETS - 1):
        for j in range(i + 1, N_BUCKETS):
            cout = (
                cumul_fraude[i]
                + review_cost * (cumul_nb[j] - cumul_nb[i])
                + (cumul_perte[N_BUCKETS] - cumul_perte[j])
            )
            if meilleur_cout is None or cout < meilleur_cout:
                meilleur_cout = cout
                meilleur_couple = (i, j)

    return round(meilleur_couple[0] / N_BUCKETS, 2), round(meilleur_couple[1] / N_BUCKETS, 2)


async def _charger_echantillon(db: AsyncSession, organization_id: uuid.UUID) -> list[Sample]:
    """Lit en base les dossiers tranchés de l'organisation."""
    resultat = await db.execute(
        select(Transaction.fraud_score, Transaction.amount, Review.verdict)
        .join(Review, Review.transaction_id == Transaction.id)
        .where(
            Transaction.organization_id == organization_id,
            Review.organization_id == organization_id,
            Review.status == ReviewStatus.DONE,
            Review.verdict.is_not(None),
            Transaction.fraud_score.is_not(None),
        )
        .order_by(Review.reviewed_at.desc())
        .limit(MAX_SAMPLES)
    )
    return [
        Sample(float(score), float(montant), verdict == ReviewVerdict.FRAUD)
        for score, montant, verdict in resultat.all()
    ]


async def recompute_thresholds(
    db: AsyncSession,
    r: redis.Redis,
    organization_id: uuid.UUID,
    apply: bool,
) -> ThresholdRecomputeResponse:
    """Calcule les seuils optimaux d'une organisation et, si demandé, les enregistre."""
    resultat = await db.execute(
        select(RiskConfig).where(RiskConfig.organization_id == organization_id)
    )
    config = resultat.scalar_one_or_none()

    review_cost = float(config.review_cost) if config else 5.0
    loss_ratio = float(config.false_reject_loss_ratio) if config else 0.10
    seuil_revue = config.review_threshold if config else settings.FREE_REVIEW_THRESHOLD
    seuil_refus = config.reject_threshold if config else settings.FREE_REJECT_THRESHOLD

    echantillon = await _charger_echantillon(db, organization_id)
    nb_fraudes = sum(1 for s in echantillon if s.is_fraud)
    cout_actuel = round(compute_cost(echantillon, seuil_revue, seuil_refus, review_cost, loss_ratio), 2)

    if len(echantillon) < MIN_SAMPLES or nb_fraudes < MIN_FRAUDS:
        return ThresholdRecomputeResponse(
            review_threshold=seuil_revue,
            reject_threshold=seuil_refus,
            current_cost=cout_actuel,
            optimal_cost=cout_actuel,
            samples_used=len(echantillon),
            applied=False,
            message=(
                f"Historique insuffisant : {len(echantillon)} dossiers tranchés dont "
                f"{nb_fraudes} fraudes (minimum : {MIN_SAMPLES} dossiers et {MIN_FRAUDS} fraudes). "
                "Les seuils actuels sont conservés."
            ),
        )

    opt_revue, opt_refus = find_optimal_thresholds(echantillon, review_cost, loss_ratio)
    cout_optimal = round(compute_cost(echantillon, opt_revue, opt_refus, review_cost, loss_ratio), 2)

    if cout_optimal >= cout_actuel:
        return ThresholdRecomputeResponse(
            review_threshold=seuil_revue,
            reject_threshold=seuil_refus,
            current_cost=cout_actuel,
            optimal_cost=cout_actuel,
            samples_used=len(echantillon),
            applied=False,
            message="Vos seuils actuels sont déjà optimaux pour votre historique.",
        )

    gain = round(cout_actuel - cout_optimal, 2)
    applied = False
    message = f"Seuils optimaux trouvés sur {len(echantillon)} dossiers : économie estimée de {gain}."

    if apply and config is not None:
        config.review_threshold = opt_revue
        config.reject_threshold = opt_refus
        await db.commit()
        await invalidate_risk_cache(r, organization_id)
        applied = True
        message += " Les nouveaux seuils ont été appliqués."
    else:
        message += " Simulation uniquement : aucun seuil n'a été modifié (utilisez apply=true pour les appliquer)."

    return ThresholdRecomputeResponse(
        review_threshold=opt_revue,
        reject_threshold=opt_refus,
        current_cost=cout_actuel,
        optimal_cost=cout_optimal,
        samples_used=len(echantillon),
        applied=applied,
        message=message,
    )
