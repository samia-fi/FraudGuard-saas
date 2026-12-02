"""Route /dashboard : statistiques d'activité de l'organisation."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as redis

from app.database import get_db
from app.dependencies import require_org_member
from app.models import Organization, User
from app.redis_client import get_redis
from app.schemas.dashboard import DashboardResponse
from app.services.metrics_service import get_dashboard

router = APIRouter(prefix="/dashboard", tags=["Tableau de bord"])


@router.get("", response_model=DashboardResponse, summary="Statistiques de l'organisation")
async def tableau_de_bord(
    days: int = Query(
        default=7, ge=1, le=90,
        description="Nombre de jours à analyser (de 1 à 90, 7 par défaut).",
    ),
    acteur: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_db),
    r: redis.Redis = Depends(get_redis),
) -> DashboardResponse:
    """Statistiques de l'organisation sur les "days" derniers jours."""
    resultat = await db.execute(
        select(Organization.plan).where(Organization.id == acteur.organization_id)
    )
    plan = resultat.scalar_one()
    return await get_dashboard(db, r, acteur.organization_id, plan, days)
