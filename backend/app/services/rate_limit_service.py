"""Quota journalier de transactions par plan, via des compteurs Redis."""

import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import redis.asyncio as redis

from app.config import settings
from app.models import PlanType


@dataclass(frozen=True)
class QuotaResult:
    """Résultat d'une vérification de quota."""
    allowed: bool
    used: int
    limit: int
    retry_after_seconds: int


def get_daily_limit(plan: PlanType) -> int:
    """Retourne la limite de transactions par jour d'un plan."""
    if plan == PlanType.PRO:
        return settings.PRO_DAILY_LIMIT
    return settings.FREE_DAILY_LIMIT


def _cle_quota(organization_id: uuid.UUID, maintenant: datetime) -> str:
    """Construit le nom de la clé Redis du compteur du jour."""
    return f"quota:{organization_id}:{maintenant:%Y-%m-%d}"


def _secondes_avant_minuit(maintenant: datetime) -> int:
    """Calcule le nombre de secondes restantes avant minuit UTC."""
    minuit = (maintenant + timedelta(days=1)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    return max(1, int((minuit - maintenant).total_seconds()))


async def consume_quota(
    r: redis.Redis, organization_id: uuid.UUID, plan: PlanType
) -> QuotaResult:
    """Compte UNE transaction et vérifie si la limite journalière est respectée."""
    maintenant = datetime.now(timezone.utc)
    cle = _cle_quota(organization_id, maintenant)
    limite = get_daily_limit(plan)
    secondes_restantes = _secondes_avant_minuit(maintenant)

    # Test and increment in one Redis operation so concurrent requests cannot
    # temporarily reserve more slots than the organization has available.
    script = """
    local used = tonumber(redis.call('GET', KEYS[1]) or '0')
    local limit = tonumber(ARGV[1])
    if used >= limit then return {used, 0} end
    used = redis.call('INCR', KEYS[1])
    redis.call('EXPIRE', KEYS[1], ARGV[2], 'NX')
    return {used, 1}
    """
    utilise, autorise = await r.eval(
        script, 1, cle, limite, secondes_restantes + 60
    )
    utilise = int(utilise)

    if not int(autorise):
        return QuotaResult(
            allowed=False,
            used=utilise,
            limit=limite,
            retry_after_seconds=secondes_restantes,
        )

    return QuotaResult(
        allowed=True,
        used=utilise,
        limit=limite,
        retry_after_seconds=secondes_restantes,
    )


async def get_usage_today(r: redis.Redis, organization_id: uuid.UUID) -> int:
    """Lit le nombre de transactions déjà notées aujourd'hui, SANS le modifier."""
    cle = _cle_quota(organization_id, datetime.now(timezone.utc))
    valeur = await r.get(cle)
    return int(valeur) if valeur is not None else 0
