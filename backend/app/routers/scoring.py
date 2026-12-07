"""Route de notation POST /api/v1/transactions/score (réponse en moins de 100 ms)."""

import logging
import time
import uuid
from datetime import datetime, timezone
from decimal import ROUND_HALF_UP, Decimal

import redis.asyncio as redis
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Response, status
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import AsyncSessionLocal, get_db
from app.dependencies import ApiKeyContext, get_api_key_context
from app.models import ApiKey, Decision, Review, ReviewStatus, Transaction
from app.redis_client import get_redis, redis_client
from app.schemas.scoring import ScoreRequest, ScoreResponse
from app.services.ai_service import ai_service
from app.services.decision_service import REASON_AI_SCORE, decide_from_score, elapsed_ms
from app.services.rate_limit_service import consume_quota
from app.services.rules_service import check_rules, load_risk_settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/transactions", tags=["Notation"])

REASON_AI_UNAVAILABLE = "AI_UNAVAILABLE"


async def _marquer_cle_utilisee(api_key_id: uuid.UUID) -> None:
    """Met à jour la date de dernière utilisation de la clé d'API (api_keys.last_used_at)."""
    try:
        if await redis_client.set(f"apikey_used:{api_key_id}", "1", nx=True, ex=300):
            async with AsyncSessionLocal() as db:
                await db.execute(
                    update(ApiKey)
                    .where(ApiKey.id == api_key_id)
                    .values(last_used_at=datetime.now(timezone.utc))
                )
                await db.commit()
    except Exception:
        logger.exception("Mise à jour de last_used_at impossible")


async def _enregistrer_transaction(
    *,
    transaction_id: uuid.UUID,
    organization_id: uuid.UUID,
    api_key_id: uuid.UUID,
    external_id: str,
    montant: Decimal,
    features: dict,
    ip_address: str | None,
    card_hash: str | None,
    country: str | None,
    fraud_score: float | None,
    decision: Decision,
    raison: str,
    latence_ms: float,
) -> None:
    """Enregistre la transaction notée (et sa revue manuelle si besoin)."""
    try:
        async with AsyncSessionLocal() as db:
            db.add(Transaction(
                id=transaction_id,
                organization_id=organization_id,
                external_id=external_id,
                amount=montant,
                features=features,
                ip_address=ip_address,
                card_hash=card_hash,
                country=country,
                fraud_score=fraud_score,
                decision=decision,
                decision_reason=raison,
                latency_ms=latence_ms,
            ))
            if decision == Decision.MANUAL_REVIEW:
                await db.flush()
                db.add(Review(
                    id=uuid.uuid4(),
                    transaction_id=transaction_id,
                    organization_id=organization_id,
                    status=ReviewStatus.PENDING,
                ))
            await db.commit()
    except Exception:
        logger.exception("Échec de l'enregistrement de la transaction %s", transaction_id)
        return

    await _marquer_cle_utilisee(api_key_id)


@router.post(
    "/score",
    response_model=ScoreResponse,
    summary="Noter une transaction (réponse < 100 ms)",
)
async def noter_transaction(
    data: ScoreRequest,
    background_tasks: BackgroundTasks,
    response: Response,
    contexte: ApiKeyContext = Depends(get_api_key_context),
    db: AsyncSession = Depends(get_db),
    r: redis.Redis = Depends(get_redis),
) -> ScoreResponse:
    """Analyse une transaction et renvoie la décision : ACCEPTED, REJECTED ou MANUAL_REVIEW."""
    debut = time.perf_counter()

    risque = await load_risk_settings(db, r, contexte.organization_id, contexte.plan)

    montant = Decimal(str(data.features.Amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    features = data.features.model_dump()

    raison_regle = check_rules(
        risque, montant, data.ip_address, data.card_hash, data.country
    )

    # Reserve a shared organization slot before running AI inference.
    quota = await consume_quota(r, contexte.organization_id, contexte.plan)
    if not quota.allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={
                "code": "DAILY_QUOTA_EXCEEDED",
                "message": "La limite quotidienne de transactions de votre organisation est atteinte.",
                "plan": contexte.plan.value,
                "daily_limit": quota.limit,
                "used_today": quota.used,
                "remaining": 0,
            },
            headers={
                "Retry-After": str(quota.retry_after_seconds),
                "X-RateLimit-Limit": str(quota.limit),
                "X-RateLimit-Remaining": "0",
            },
        )
    response.headers["X-RateLimit-Limit"] = str(quota.limit)
    response.headers["X-RateLimit-Remaining"] = str(max(0, quota.limit - quota.used))

    if raison_regle is not None:
        decision = Decision.REJECTED
        fraud_score = None
        raison = raison_regle
    else:
        try:
            fraud_score = await ai_service.predict(features)
            decision = decide_from_score(
                fraud_score, risque.review_threshold, risque.reject_threshold
            )
            raison = REASON_AI_SCORE
        except Exception:
            logger.exception("Erreur de l'IA lors de la notation")
            fraud_score = None
            decision = Decision.MANUAL_REVIEW
            raison = REASON_AI_UNAVAILABLE

    latence = elapsed_ms(debut)
    transaction_id = uuid.uuid4()

    background_tasks.add_task(
        _enregistrer_transaction,
        transaction_id=transaction_id,
        organization_id=contexte.organization_id,
        api_key_id=contexte.api_key_id,
        external_id=data.external_id,
        montant=montant,
        features=features,
        ip_address=data.ip_address,
        card_hash=data.card_hash,
        country=data.country,
        fraud_score=fraud_score,
        decision=decision,
        raison=raison,
        latence_ms=latence,
    )

    return ScoreResponse(
        transaction_id=transaction_id,
        external_id=data.external_id,
        decision=decision,
        fraud_score=round(fraud_score, 4) if fraud_score is not None else None,
        reason=raison,
        latency_ms=latence,
    )
