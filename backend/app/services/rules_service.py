"""Règles métier du marchand (blocklists, montant maximal) et chargement de ses réglages
avec cache Redis."""

import json
import uuid
from dataclasses import dataclass
from decimal import Decimal

import redis.asyncio as redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import BlocklistEntry, BlocklistType, PlanType, RiskConfig

RISK_CACHE_TTL = 60

REASON_BLOCKLIST_IP = "RULE_BLOCKLIST_IP"
REASON_BLOCKLIST_CARD = "RULE_BLOCKLIST_CARD"
REASON_BLOCKLIST_COUNTRY = "RULE_BLOCKLIST_COUNTRY"
REASON_MAX_AMOUNT = "RULE_MAX_AMOUNT"


@dataclass(frozen=True)
class RiskSettings:
    """Les réglages de risque d'une organisation, prêts à l'emploi."""
    review_threshold: float
    reject_threshold: float
    max_amount: Decimal | None
    blocked_ips: frozenset[str]
    blocked_cards: frozenset[str]
    blocked_countries: frozenset[str]


def _vers_json(risk: RiskSettings) -> str:
    """Transforme les réglages en texte JSON pour les mettre dans Redis."""
    return json.dumps({
        "review_threshold": risk.review_threshold,
        "reject_threshold": risk.reject_threshold,
        "max_amount": str(risk.max_amount) if risk.max_amount is not None else None,
        "blocked_ips": sorted(risk.blocked_ips),
        "blocked_cards": sorted(risk.blocked_cards),
        "blocked_countries": sorted(risk.blocked_countries),
    })


def _depuis_json(texte: str) -> RiskSettings:
    """Reconstruit les réglages à partir du texte JSON lu dans Redis."""
    d = json.loads(texte)
    return RiskSettings(
        review_threshold=d["review_threshold"],
        reject_threshold=d["reject_threshold"],
        max_amount=Decimal(d["max_amount"]) if d["max_amount"] is not None else None,
        blocked_ips=frozenset(d["blocked_ips"]),
        blocked_cards=frozenset(d["blocked_cards"]),
        blocked_countries=frozenset(d["blocked_countries"]),
    )


def _cle_cache(organization_id: uuid.UUID, plan: PlanType) -> str:
    """Nom de la clé Redis des réglages d'une organisation."""
    return f"risk:{organization_id}:{plan.value}"


async def invalidate_risk_cache(r: redis.Redis, organization_id: uuid.UUID) -> None:
    """Supprime les réglages d'une organisation du cache Redis."""
    await r.delete(
        _cle_cache(organization_id, PlanType.FREE),
        _cle_cache(organization_id, PlanType.PRO),
    )


async def load_risk_settings(
    db: AsyncSession,
    r: redis.Redis,
    organization_id: uuid.UUID,
    plan: PlanType,
) -> RiskSettings:
    """Charge les réglages de risque d'une organisation (avec cache Redis)."""
    if plan == PlanType.FREE:
        return RiskSettings(
            review_threshold=settings.FREE_REVIEW_THRESHOLD,
            reject_threshold=settings.FREE_REJECT_THRESHOLD,
            max_amount=None,
            blocked_ips=frozenset(),
            blocked_cards=frozenset(),
            blocked_countries=frozenset(),
        )

    cle = _cle_cache(organization_id, plan)
    en_cache = await r.get(cle)
    if en_cache is not None:
        return _depuis_json(en_cache)

    resultat = await db.execute(
        select(RiskConfig).where(RiskConfig.organization_id == organization_id)
    )
    config = resultat.scalar_one_or_none()

    resultat = await db.execute(
        select(BlocklistEntry.entry_type, BlocklistEntry.value).where(
            BlocklistEntry.organization_id == organization_id
        )
    )
    ips: set[str] = set()
    cartes: set[str] = set()
    pays: set[str] = set()
    for type_entree, valeur in resultat.all():
        if type_entree == BlocklistType.IP:
            ips.add(valeur)
        elif type_entree == BlocklistType.CARD:
            cartes.add(valeur)
        elif type_entree == BlocklistType.COUNTRY:
            pays.add(valeur)

    risk = RiskSettings(
        review_threshold=config.review_threshold if config else settings.FREE_REVIEW_THRESHOLD,
        reject_threshold=config.reject_threshold if config else settings.FREE_REJECT_THRESHOLD,
        max_amount=config.max_amount if config else None,
        blocked_ips=frozenset(ips),
        blocked_cards=frozenset(cartes),
        blocked_countries=frozenset(pays),
    )

    await r.set(cle, _vers_json(risk), ex=RISK_CACHE_TTL)
    return risk


def check_rules(
    risk: RiskSettings,
    amount: Decimal,
    ip_address: str | None,
    card_hash: str | None,
    country: str | None,
) -> str | None:
    """Applique les règles métier à une transaction (Étape 1)."""
    if ip_address is not None and ip_address in risk.blocked_ips:
        return REASON_BLOCKLIST_IP

    if card_hash is not None and card_hash in risk.blocked_cards:
        return REASON_BLOCKLIST_CARD

    if country is not None and country in risk.blocked_countries:
        return REASON_BLOCKLIST_COUNTRY

    if risk.max_amount is not None and amount > risk.max_amount:
        return REASON_MAX_AMOUNT

    return None
