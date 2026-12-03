"""Webhooks signés (HMAC-SHA256) vers les marchands, avec nouvelles tentatives."""

import asyncio
import json
import logging
import time
import uuid
from datetime import datetime, timedelta, timezone

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import AsyncSessionLocal
from app.models import DeliveryStatus, PlanType, RiskConfig, WebhookDelivery
from app.security import sign_webhook

logger = logging.getLogger(__name__)

BACKOFF_SECONDS = [60, 300, 1800, 7200]

RETRY_LOOP_INTERVAL_SECONDS = 30

EVENT_NAME = "review.decided"


def build_review_payload(
    review_id: uuid.UUID,
    transaction_id: uuid.UUID,
    external_id: str,
    verdict: str,
    comment: str | None,
    reviewed_at: datetime,
    fraud_score: float | None,
) -> dict:
    """Construit le contenu (JSON) du webhook d'une décision de revue."""
    return {
        "event": EVENT_NAME,
        "review_id": str(review_id),
        "transaction_id": str(transaction_id),
        "external_id": external_id,
        "verdict": verdict,
        "comment": comment,
        "fraud_score": fraud_score,
        "reviewed_at": reviewed_at.isoformat(),
    }


def prochain_delai(attempts: int) -> timedelta:
    """Donne le délai avant la prochaine tentative, selon le nombre de tentatives déjà faites."""
    indice = min(max(attempts, 1) - 1, len(BACKOFF_SECONDS) - 1)
    return timedelta(seconds=BACKOFF_SECONDS[indice])


def build_signed_request(secret: str, delivery_id: uuid.UUID, payload: dict) -> tuple[str, dict]:
    """Prépare le corps et les en-têtes (headers) d'un envoi, SIGNÉS."""
    corps = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    horodatage = str(int(time.time()))
    signature = sign_webhook(secret, horodatage, corps)
    entetes = {
        "Content-Type": "application/json",
        "User-Agent": "FraudGuard-Webhook/1.0",
        "X-FraudGuard-Event": EVENT_NAME,
        "X-FraudGuard-Delivery": str(delivery_id),
        "X-FraudGuard-Timestamp": horodatage,
        "X-FraudGuard-Signature": f"sha256={signature}",
    }
    return corps, entetes


async def create_delivery(
    db: AsyncSession,
    organization_id: uuid.UUID,
    plan: PlanType,
    payload: dict,
) -> uuid.UUID | None:
    """Enregistre un envoi de webhook à effectuer (statut PENDING)."""
    if plan != PlanType.PRO:
        return None

    resultat = await db.execute(
        select(RiskConfig.webhook_url).where(RiskConfig.organization_id == organization_id)
    )
    url = resultat.scalar_one_or_none()
    if not url:
        return None

    livraison = WebhookDelivery(
        id=uuid.uuid4(),
        organization_id=organization_id,
        review_id=uuid.UUID(payload["review_id"]),
        payload=payload,
        status=DeliveryStatus.PENDING,
        attempts=0,
        next_retry_at=datetime.now(timezone.utc) + timedelta(seconds=60),
    )
    db.add(livraison)
    return livraison.id


async def attempt_delivery(delivery_id: uuid.UUID) -> None:
    """Effectue UNE tentative d'envoi d'un webhook, puis enregistre le résultat."""
    async with AsyncSessionLocal() as db:
        resultat = await db.execute(
            select(WebhookDelivery)
            .where(
                WebhookDelivery.id == delivery_id,
                WebhookDelivery.status == DeliveryStatus.PENDING,
            )
            .with_for_update(skip_locked=True)
        )
        livraison = resultat.scalar_one_or_none()
        if livraison is None:
            return

        resultat = await db.execute(
            select(RiskConfig.webhook_url, RiskConfig.webhook_secret).where(
                RiskConfig.organization_id == livraison.organization_id
            )
        )
        ligne = resultat.first()
        if ligne is None or not ligne.webhook_url:
            livraison.status = DeliveryStatus.FAILED
            livraison.last_error = "Aucune URL de webhook configurée."
            livraison.next_retry_at = None
            await db.commit()
            return

        livraison.attempts += 1
        erreur: str | None = None
        try:
            corps, entetes = build_signed_request(
                ligne.webhook_secret, livraison.id, livraison.payload
            )
            async with httpx.AsyncClient(
                timeout=settings.WEBHOOK_TIMEOUT_SECONDS, follow_redirects=False
            ) as client:
                reponse = await client.post(
                    ligne.webhook_url, content=corps.encode("utf-8"), headers=entetes
                )
            if not (200 <= reponse.status_code < 300):
                erreur = f"HTTP {reponse.status_code}"
        except httpx.HTTPError as e:
            erreur = type(e).__name__

        if erreur is None:
            livraison.status = DeliveryStatus.SUCCESS
            livraison.last_error = None
            livraison.next_retry_at = None
        else:
            livraison.last_error = erreur
            if livraison.attempts >= settings.WEBHOOK_MAX_ATTEMPTS:
                livraison.status = DeliveryStatus.FAILED
                livraison.next_retry_at = None
                logger.warning("Webhook %s abandonné après %s tentatives : %s",
                               livraison.id, livraison.attempts, erreur)
            else:
                livraison.next_retry_at = datetime.now(timezone.utc) + prochain_delai(livraison.attempts)

        await db.commit()


async def process_due_webhooks() -> int:
    """Relance tous les envois PENDING dont l'échéance est arrivée."""
    async with AsyncSessionLocal() as db:
        resultat = await db.execute(
            select(WebhookDelivery.id)
            .where(
                WebhookDelivery.status == DeliveryStatus.PENDING,
                WebhookDelivery.next_retry_at <= datetime.now(timezone.utc),
            )
            .order_by(WebhookDelivery.next_retry_at)
            .limit(50)
        )
        identifiants = [ligne[0] for ligne in resultat.all()]

    for identifiant in identifiants:
        await attempt_delivery(identifiant)
    return len(identifiants)


async def retry_pending_webhooks_loop() -> None:
    """Boucle infinie qui réessaie les webhooks en attente, toutes les 30 secondes."""
    while True:
        try:
            await process_due_webhooks()
        except asyncio.CancelledError:
            raise
        except Exception as erreur:
            logger.error(
                "Webhook retry loop failed (%s).",
                type(erreur).__name__,
            )
        await asyncio.sleep(RETRY_LOOP_INTERVAL_SECONDS)
