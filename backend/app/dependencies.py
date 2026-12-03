"""Dépendances FastAPI : authentification par JWT ou par clé d'API, et contrôle des rôles."""

import json
import uuid
from dataclasses import dataclass

import redis.asyncio as redis
from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import ApiKey, Organization, PlanType, User, UserRole
from app.redis_client import get_redis
from app.security import decode_access_token, hash_api_key

bearer_scheme = HTTPBearer(auto_error=False)
api_key_scheme = APIKeyHeader(name="X-API-Key", auto_error=False)

API_KEY_CACHE_TTL = 60


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Identifie l'utilisateur connecté à partir de son jeton JWT."""
    erreur_401 = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Non authentifié : jeton manquant ou invalide.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise erreur_401

    payload = decode_access_token(credentials.credentials)
    if payload is None:
        raise erreur_401

    try:
        user_id = uuid.UUID(payload["sub"])
    except ValueError:
        raise erreur_401

    resultat = await db.execute(select(User).where(User.id == user_id))
    user = resultat.scalar_one_or_none()
    if user is None or not user.is_active:
        raise erreur_401

    try:
        token_auth_version = int(payload.get("auth_version", 0))
    except (TypeError, ValueError):
        raise erreur_401
    if token_auth_version != user.auth_version:
        raise erreur_401

    return user


def require_roles(*roles_autorises: UserRole):
    """Fabrique un gardien qui n'autorise que certains RÔLES (RBAC)."""
    async def verifier_role(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles_autorises:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Accès refusé : votre rôle ne permet pas cette action.",
            )
        return user

    return verifier_role


require_super_admin = require_roles(UserRole.SUPER_ADMIN)

require_owner = require_roles(UserRole.OWNER)

require_admin = require_roles(UserRole.OWNER, UserRole.ADMIN)

require_org_member = require_roles(UserRole.OWNER, UserRole.ADMIN, UserRole.MEMBER)


@dataclass(frozen=True)
class ApiKeyContext:
    """Le "résultat" d'une authentification par clé d'API."""
    api_key_id: uuid.UUID
    organization_id: uuid.UUID
    plan: PlanType


def _cache_key(key_hash: str) -> str:
    """Nom de la clé Redis utilisée pour mettre en cache une clé d'API."""
    return f"apikey:{key_hash}"


async def invalidate_api_key_cache(r: redis.Redis, key_hash: str) -> None:
    """Supprime une clé d'API du cache Redis."""
    await r.delete(_cache_key(key_hash))


async def get_api_key_context(
    x_api_key: str | None = Depends(api_key_scheme),
    db: AsyncSession = Depends(get_db),
    r: redis.Redis = Depends(get_redis),
) -> ApiKeyContext:
    """Authentifie un marchand à partir de son header "X-API-Key"."""
    erreur_401 = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Clé d'API manquante ou invalide.",
    )

    if not x_api_key:
        raise erreur_401

    key_hash = hash_api_key(x_api_key)

    en_cache = await r.get(_cache_key(key_hash))
    if en_cache is not None:
        donnees = json.loads(en_cache)
        return ApiKeyContext(
            api_key_id=uuid.UUID(donnees["api_key_id"]),
            organization_id=uuid.UUID(donnees["organization_id"]),
            plan=PlanType(donnees["plan"]),
        )

    resultat = await db.execute(
        select(ApiKey.id, ApiKey.organization_id, Organization.plan)
        .join(Organization, Organization.id == ApiKey.organization_id)
        .where(ApiKey.key_hash == key_hash, ApiKey.is_active.is_(True))
    )
    ligne = resultat.first()

    if ligne is None:
        raise erreur_401

    contexte = ApiKeyContext(
        api_key_id=ligne.id,
        organization_id=ligne.organization_id,
        plan=ligne.plan,
    )

    await r.set(
        _cache_key(key_hash),
        json.dumps({
            "api_key_id": str(contexte.api_key_id),
            "organization_id": str(contexte.organization_id),
            "plan": contexte.plan.value,
        }),
        ex=API_KEY_CACHE_TTL,
    )

    return contexte
