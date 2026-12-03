"""Routes /risk-config : règles, seuils, coûts, liste de blocage et recalcul des seuils."""

import uuid

import redis.asyncio as redis
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.dependencies import require_admin
from app.models import BlocklistEntry, Organization, PlanType, RiskConfig, User
from app.redis_client import get_redis
from app.schemas.risk_config import (
    BlocklistEntryCreate,
    BlocklistEntryResponse,
    RiskConfigResponse,
    RiskConfigUpdate,
    ThresholdRecomputeRequest,
    ThresholdRecomputeResponse,
)
from app.services.rules_service import invalidate_risk_cache
from app.services.threshold_service import recompute_thresholds

router = APIRouter(prefix="/risk-config", tags=["Configuration risque"])

MESSAGE_PRO = "Cette fonctionnalité est réservée au plan Pro."

CHAMPS_PRO = {"max_amount", "review_threshold", "reject_threshold", "webhook_url"}
CHAMPS_NULLABLES = {"max_amount", "webhook_url"}

MAX_BLOCKLIST = 10_000


async def _charger_plan(db: AsyncSession, acteur: User) -> PlanType:
    """Lit le plan d'abonnement de l'organisation de l'utilisateur connecté."""
    resultat = await db.execute(
        select(Organization.plan).where(Organization.id == acteur.organization_id)
    )
    return resultat.scalar_one()


async def _charger_config(db: AsyncSession, organization_id: uuid.UUID) -> RiskConfig:
    """Charge la configuration de risque de l'organisation."""
    resultat = await db.execute(
        select(RiskConfig).where(RiskConfig.organization_id == organization_id)
    )
    config = resultat.scalar_one_or_none()
    if config is None:
        config = RiskConfig(organization_id=organization_id)
        db.add(config)
        await db.commit()
        await db.refresh(config)
    return config


def _exiger_plan_pro(plan: PlanType) -> None:
    """Lève une erreur 403 si l'organisation n'est pas en plan Pro."""
    if plan != PlanType.PRO:
        raise HTTPException(status.HTTP_403_FORBIDDEN, MESSAGE_PRO)


@router.get("", response_model=RiskConfigResponse, summary="Lire la configuration de risque")
async def lire_configuration(
    acteur: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Renvoie la configuration sans créer de ligne si elle n'existe pas encore."""
    resultat = await db.execute(
        select(RiskConfig).where(RiskConfig.organization_id == acteur.organization_id)
    )
    config = resultat.scalar_one_or_none()
    if config is not None:
        return config

    return RiskConfigResponse(
        max_amount=None,
        review_threshold=settings.FREE_REVIEW_THRESHOLD,
        reject_threshold=settings.FREE_REJECT_THRESHOLD,
        review_cost=5.0,
        false_reject_loss_ratio=0.10,
        webhook_url=None,
    )


@router.patch("", response_model=RiskConfigResponse, summary="Modifier la configuration de risque")
async def modifier_configuration(
    data: RiskConfigUpdate,
    acteur: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
    r: redis.Redis = Depends(get_redis),
):
    """Modifie la configuration de risque (mise à jour PARTIELLE)."""
    modifications = data.model_dump(exclude_unset=True)

    plan = await _charger_plan(db, acteur)
    if plan != PlanType.PRO and CHAMPS_PRO & modifications.keys():
        raise HTTPException(status.HTTP_403_FORBIDDEN, MESSAGE_PRO)

    for champ, valeur in modifications.items():
        if valeur is None and champ not in CHAMPS_NULLABLES:
            raise HTTPException(422, f"Le champ « {champ} » ne peut pas être null.")

    config = await _charger_config(db, acteur.organization_id)

    nouveau_seuil_revue = modifications.get("review_threshold", config.review_threshold)
    nouveau_seuil_refus = modifications.get("reject_threshold", config.reject_threshold)
    if nouveau_seuil_refus <= nouveau_seuil_revue:
        raise HTTPException(
            422, "Le seuil de refus doit être strictement supérieur au seuil de revue."
        )

    for champ, valeur in modifications.items():
        setattr(config, champ, valeur)
    await db.commit()

    await invalidate_risk_cache(r, acteur.organization_id)
    return config


@router.get(
    "/blocklist",
    response_model=list[BlocklistEntryResponse],
    summary="Lister les éléments bloqués",
)
async def lister_blocklist(
    acteur: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Liste les IP, cartes et pays bloqués de l'organisation, du plus récent au plus ancien."""
    resultat = await db.execute(
        select(BlocklistEntry)
        .where(BlocklistEntry.organization_id == acteur.organization_id)
        .order_by(BlocklistEntry.created_at.desc())
    )
    return list(resultat.scalars().all())


@router.post(
    "/blocklist",
    response_model=BlocklistEntryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Bloquer une IP, une carte ou un pays",
)
async def ajouter_blocklist(
    data: BlocklistEntryCreate,
    acteur: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
    r: redis.Redis = Depends(get_redis),
):
    """Ajoute un élément à la liste de blocage (plan Pro)."""
    _exiger_plan_pro(await _charger_plan(db, acteur))

    resultat = await db.execute(
        select(func.count()).where(BlocklistEntry.organization_id == acteur.organization_id)
    )
    if resultat.scalar_one() >= MAX_BLOCKLIST:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"La liste de blocage est pleine ({MAX_BLOCKLIST} éléments maximum).",
        )

    entree = BlocklistEntry(
        id=uuid.uuid4(),
        organization_id=acteur.organization_id,
        entry_type=data.entry_type,
        value=data.value,
    )
    db.add(entree)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Cet élément est déjà dans la liste de blocage.")

    await db.refresh(entree)
    await invalidate_risk_cache(r, acteur.organization_id)
    return entree


@router.delete(
    "/blocklist/{entry_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Débloquer un élément",
)
async def supprimer_blocklist(
    entry_id: uuid.UUID,
    acteur: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
    r: redis.Redis = Depends(get_redis),
) -> Response:
    """Retire un élément de la liste de blocage."""
    resultat = await db.execute(
        delete(BlocklistEntry).where(
            BlocklistEntry.id == entry_id,
            BlocklistEntry.organization_id == acteur.organization_id,
        )
    )
    if resultat.rowcount == 0:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Élément introuvable.")

    await db.commit()
    await invalidate_risk_cache(r, acteur.organization_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/recompute-thresholds",
    response_model=ThresholdRecomputeResponse,
    summary="Recalculer les seuils optimaux (plan Pro)",
)
async def recalculer_seuils(
    data: ThresholdRecomputeRequest | None = None,
    acteur: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
    r: redis.Redis = Depends(get_redis),
) -> ThresholdRecomputeResponse:
    """Calcule les seuils (revue et refus) qui minimisent le coût total du marchand."""
    _exiger_plan_pro(await _charger_plan(db, acteur))
    appliquer = data.apply if data is not None else False
    return await recompute_thresholds(db, r, acteur.organization_id, appliquer)
