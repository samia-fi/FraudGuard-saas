"""Routes /api-keys : création, liste et révocation des clés d'API."""

import uuid

import redis.asyncio as redis
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import invalidate_api_key_cache, require_admin
from app.models import ApiKey, User
from app.redis_client import get_redis
from app.schemas.api_key import ApiKeyCreate, ApiKeyCreatedResponse, ApiKeyResponse
from app.security import generate_api_key

router = APIRouter(prefix="/api-keys", tags=["Clés d'API"])


@router.post(
    "",
    response_model=ApiKeyCreatedResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer une clé d'API",
)
async def creer_cle(
    data: ApiKeyCreate,
    acteur: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> ApiKeyCreatedResponse:
    """Crée une nouvelle clé d'API pour l'organisation."""
    cle_complete, prefixe, cle_hash = generate_api_key()

    cle = ApiKey(
        id=uuid.uuid4(),
        organization_id=acteur.organization_id,
        name=data.name,
        prefix=prefixe,
        key_hash=cle_hash,
    )
    db.add(cle)
    await db.commit()
    await db.refresh(cle)

    return ApiKeyCreatedResponse(
        id=cle.id,
        name=cle.name,
        prefix=cle.prefix,
        is_active=cle.is_active,
        last_used_at=cle.last_used_at,
        created_at=cle.created_at,
        api_key=cle_complete,
    )


@router.get("", response_model=list[ApiKeyResponse], summary="Lister les clés d'API")
async def lister_cles(
    acteur: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> list[ApiKey]:
    """Liste les clés de l'organisation (actives et révoquées), la plus récente d'abord."""
    resultat = await db.execute(
        select(ApiKey)
        .where(ApiKey.organization_id == acteur.organization_id)
        .order_by(ApiKey.created_at.desc())
    )
    return list(resultat.scalars().all())


@router.delete(
    "/{key_id}",
    response_model=ApiKeyResponse,
    summary="Révoquer une clé d'API",
)
async def revoquer_cle(
    key_id: uuid.UUID,
    acteur: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
    r: redis.Redis = Depends(get_redis),
) -> ApiKey:
    """Révoque une clé d'API : elle est refusée immédiatement."""
    resultat = await db.execute(
        select(ApiKey).where(
            ApiKey.id == key_id,
            ApiKey.organization_id == acteur.organization_id,
        )
    )
    cle = resultat.scalar_one_or_none()
    if cle is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Clé d'API introuvable.")

    cle.is_active = False
    await db.commit()

    await invalidate_api_key_cache(r, cle.key_hash)
    return cle
