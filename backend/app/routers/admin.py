"""Routes /admin : organisations et plans (Super-admin)."""

import uuid
from datetime import datetime, timedelta, timezone

import redis.asyncio as redis
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import invalidate_api_key_cache, require_super_admin
from app.models import ApiKey, Organization, Transaction, User
from app.redis_client import get_redis
from app.schemas.admin import AdminOrganizationResponse, PlanUpdate
from app.services.rules_service import invalidate_risk_cache

router = APIRouter(prefix="/admin", tags=["Super-admin"])


@router.get(
    "/organizations",
    response_model=list[AdminOrganizationResponse],
    summary="Lister toutes les organisations",
)
async def lister_organisations(
    limit: int = Query(default=50, ge=1, le=200, description="Nombre d'organisations par page."),
    offset: int = Query(default=0, ge=0, description="Nombre d'organisations à sauter."),
    _: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
) -> list[AdminOrganizationResponse]:
    """Liste les organisations clientes, de la plus récente à la plus ancienne."""
    il_y_a_30_jours = datetime.now(timezone.utc) - timedelta(days=30)

    nb_utilisateurs = (
        select(func.count())
        .where(User.organization_id == Organization.id)
        .correlate(Organization)
        .scalar_subquery()
    )
    nb_transactions = (
        select(func.count())
        .where(
            Transaction.organization_id == Organization.id,
            Transaction.created_at >= il_y_a_30_jours,
        )
        .correlate(Organization)
        .scalar_subquery()
    )

    resultat = await db.execute(
        select(Organization, nb_utilisateurs, nb_transactions)
        .order_by(Organization.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return [
        AdminOrganizationResponse(
            id=organisation.id,
            name=organisation.name,
            plan=organisation.plan,
            created_at=organisation.created_at,
            users_count=utilisateurs,
            transactions_30d=transactions,
        )
        for organisation, utilisateurs, transactions in resultat.all()
    ]


@router.patch(
    "/organizations/{org_id}/plan",
    response_model=AdminOrganizationResponse,
    summary="Changer le plan d'une organisation",
)
async def changer_plan(
    org_id: uuid.UUID,
    data: PlanUpdate,
    _: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
    r: redis.Redis = Depends(get_redis),
) -> AdminOrganizationResponse:
    """Fait passer une organisation en plan GRATUIT ou PRO."""
    resultat = await db.execute(select(Organization).where(Organization.id == org_id))
    organisation = resultat.scalar_one_or_none()
    if organisation is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Organisation introuvable.")

    organisation.plan = data.plan
    await db.commit()

    await invalidate_risk_cache(r, org_id)
    resultat = await db.execute(select(ApiKey.key_hash).where(ApiKey.organization_id == org_id))
    for (cle_hash,) in resultat.all():
        await invalidate_api_key_cache(r, cle_hash)

    il_y_a_30_jours = datetime.now(timezone.utc) - timedelta(days=30)
    resultat = await db.execute(
        select(func.count()).where(User.organization_id == org_id)
    )
    nb_utilisateurs = resultat.scalar_one()
    resultat = await db.execute(
        select(func.count()).where(
            Transaction.organization_id == org_id,
            Transaction.created_at >= il_y_a_30_jours,
        )
    )
    nb_transactions = resultat.scalar_one()

    return AdminOrganizationResponse(
        id=organisation.id,
        name=organisation.name,
        plan=organisation.plan,
        created_at=organisation.created_at,
        users_count=nb_utilisateurs,
        transactions_30d=nb_transactions,
    )
