"""Routes /auth : inscription, connexion et acceptation d'invitation."""

import hashlib
import hmac
import logging
import uuid
from datetime import datetime, timedelta, timezone

import redis.asyncio as redis
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import AsyncSessionLocal, get_db
from app.dependencies import get_current_user
from app.models import (
    Invitation,
    Organization,
    PasswordResetToken,
    PlanType,
    RiskConfig,
    User,
    UserRole,
)
from app.redis_client import get_redis
from app.schemas.auth import (
    AcceptInvitationRequest,
    LoginRequest,
    MeResponse,
    PasswordResetConfirm,
    PasswordResetRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.security import (
    create_access_token,
    generate_password_reset_token,
    hash_invitation_token,
    hash_password_reset_token,
    hash_password,
    verify_password,
)
from app.services.email_service import (
    password_reset_email_configured,
    send_password_reset_email,
)

router = APIRouter(prefix="/auth", tags=["Authentification"])
logger = logging.getLogger(__name__)

_hash_factice: str | None = None


async def _obtenir_hash_factice() -> str:
    """Retourne un hash bcrypt bidon, calculé une seule fois."""
    global _hash_factice
    if _hash_factice is None:
        _hash_factice = await hash_password("mot-de-passe-factice-1")
    return _hash_factice


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un compte et une organisation",
)
async def register(data: RegisterRequest, db: AsyncSession = Depends(get_db)) -> User:
    """Inscription d'un nouveau marchand."""
    existant = await db.execute(select(User.id).where(User.email == data.email))
    if existant.first() is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Un compte existe déjà avec cet e-mail.")

    organisation = Organization(id=uuid.uuid4(), name=data.organization_name, plan=PlanType.FREE)
    db.add(organisation)
    await db.flush()

    utilisateur = User(
        id=uuid.uuid4(),
        organization_id=organisation.id,
        email=data.email,
        full_name=(data.full_name.strip() or None) if data.full_name else None,
        hashed_password=await hash_password(data.password),
        role=UserRole.OWNER,
    )
    db.add_all([RiskConfig(organization_id=organisation.id), utilisateur])

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Un compte existe déjà avec cet e-mail.")

    await db.refresh(utilisateur)
    return utilisateur


@router.post("/login", response_model=TokenResponse, summary="Se connecter")
async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    """Connexion d'un utilisateur : renvoie un jeton JWT."""
    resultat = await db.execute(select(User).where(User.email == data.email))
    utilisateur = resultat.scalar_one_or_none()

    hash_a_verifier = utilisateur.hashed_password if utilisateur else await _obtenir_hash_factice()
    mot_de_passe_correct = await verify_password(data.password, hash_a_verifier)

    if utilisateur is None or not mot_de_passe_correct or not utilisateur.is_active:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "E-mail ou mot de passe incorrect.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return TokenResponse(
        access_token=create_access_token(
            utilisateur.id, utilisateur.auth_version
        ),
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post(
    "/accept-invitation",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer son compte via une invitation",
)
async def accept_invitation(
    data: AcceptInvitationRequest, db: AsyncSession = Depends(get_db)
) -> User:
    """Le collègue invité crée son compte avec le jeton reçu par e-mail."""
    erreur_invitation = HTTPException(
        status.HTTP_400_BAD_REQUEST, "Invitation invalide ou expirée."
    )

    resultat = await db.execute(
        select(Invitation)
        .where(Invitation.token_hash == hash_invitation_token(data.token))
        .with_for_update()
    )
    invitation = resultat.scalar_one_or_none()

    maintenant = datetime.now(timezone.utc)
    if invitation is None or invitation.accepted_at is not None or invitation.expires_at < maintenant:
        raise erreur_invitation

    existant = await db.execute(select(User.id).where(User.email == invitation.email))
    if existant.first() is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Un compte existe déjà avec cet e-mail.")

    utilisateur = User(
        id=uuid.uuid4(),
        organization_id=invitation.organization_id,
        email=invitation.email,
        hashed_password=await hash_password(data.password),
        role=invitation.role,
    )
    db.add(utilisateur)
    invitation.accepted_at = maintenant

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Un compte existe déjà avec cet e-mail.")

    await db.refresh(utilisateur)
    return utilisateur


@router.get("/me", response_model=MeResponse, summary="Qui suis-je ?")
async def me(
    utilisateur: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MeResponse:
    """Return the authenticated user with the existing organization name."""
    result = await db.execute(
        select(User, Organization.name)
        .outerjoin(Organization, Organization.id == User.organization_id)
        .where(User.id == utilisateur.id)
    )
    user, organization_name = result.one()
    return MeResponse.model_validate(user).model_copy(
        update={"organization_name": organization_name}
    )


def _password_reset_rate_key(kind: str, value: str) -> str:
    digest = hmac.new(
        settings.JWT_SECRET_KEY.encode("utf-8"),
        f"{kind}:{value}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return f"password_reset:request:{kind}:{digest}"


async def _allow_password_reset_request(
    r: redis.Redis, email: str, remote_ip: str
) -> bool:
    keys = [
        _password_reset_rate_key("email", email),
        _password_reset_rate_key("ip", remote_ip),
    ]
    async with r.pipeline(transaction=True) as pipe:
        for key in keys:
            pipe.incr(key)
            pipe.expire(
                key,
                settings.PASSWORD_RESET_RATE_LIMIT_WINDOW_SECONDS,
                nx=True,
            )
        results = await pipe.execute()
    counts = (int(results[0]), int(results[2]))
    return all(count <= settings.PASSWORD_RESET_RATE_LIMIT_COUNT for count in counts)


async def _deliver_password_reset_email(
    email: str, raw_token: str, token_hash: str
) -> None:
    """Send reset mail after the response and revoke tokens if delivery fails."""
    if await send_password_reset_email(email, raw_token):
        return

    async with AsyncSessionLocal() as session:
        try:
            await session.execute(
                update(PasswordResetToken)
                .where(
                    PasswordResetToken.token_hash == token_hash,
                    PasswordResetToken.used_at.is_(None),
                )
                .values(used_at=datetime.now(timezone.utc))
            )
            await session.commit()
        except Exception:
            await session.rollback()
            logger.warning("Could not revoke an undelivered password reset token.")


@router.post(
    "/password-reset/request",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Demander une réinitialisation du mot de passe",
)
async def request_password_reset(
    data: PasswordResetRequest,
    request: Request,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    r: redis.Redis = Depends(get_redis),
):
    """Send a reset email if configured without revealing account existence."""
    if not password_reset_email_configured():
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Le service de réinitialisation est temporairement indisponible.",
        )

    remote_ip = request.client.host if request.client else "unknown"
    if not await _allow_password_reset_request(r, str(data.email), remote_ip):
        return {"message": "Si le compte existe, des instructions seront envoyées."}

    result = await db.execute(
        select(User)
        .where(User.email == data.email, User.is_active.is_(True))
        .with_for_update()
    )
    user = result.scalar_one_or_none()
    if user is None:
        return {"message": "Si le compte existe, des instructions seront envoyées."}

    raw_token, token_hash = generate_password_reset_token()
    now = datetime.now(timezone.utc)
    try:
        await db.execute(
            update(PasswordResetToken)
            .where(
                PasswordResetToken.user_id == user.id,
                PasswordResetToken.used_at.is_(None),
            )
            .values(used_at=now)
        )
        db.add(
            PasswordResetToken(
                id=uuid.uuid4(),
                user_id=user.id,
                token_hash=token_hash,
                expires_at=now + timedelta(
                    minutes=settings.PASSWORD_RESET_EXPIRE_MINUTES
                ),
            )
        )
        await db.commit()
    except Exception:
        await db.rollback()
        raise

    background_tasks.add_task(
        _deliver_password_reset_email, user.email, raw_token, token_hash
    )
    return {"message": "Si le compte existe, des instructions seront envoyées."}


@router.post(
    "/password-reset/confirm",
    summary="Confirmer une réinitialisation du mot de passe",
)
async def confirm_password_reset(
    data: PasswordResetConfirm,
    db: AsyncSession = Depends(get_db),
):
    """Consume a valid single-use reset token and update the bcrypt hash."""
    now = datetime.now(timezone.utc)
    token_hash = hash_password_reset_token(data.token)
    token_user_id = await db.scalar(
        select(PasswordResetToken.user_id).where(
            PasswordResetToken.token_hash == token_hash
        )
    )
    if token_user_id is None:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Jeton de réinitialisation invalide ou expiré.",
        )

    try:
        # Keep lock order consistent with issuance: user row first, token rows second.
        user_result = await db.execute(
            select(User)
            .where(User.id == token_user_id, User.is_active.is_(True))
            .with_for_update()
        )
        user = user_result.scalar_one_or_none()
        token_result = await db.execute(
            select(PasswordResetToken)
            .where(PasswordResetToken.token_hash == token_hash)
            .with_for_update()
        )
        reset_token = token_result.scalar_one_or_none()
        if (
            user is None
            or reset_token is None
            or reset_token.user_id != token_user_id
            or reset_token.used_at is not None
            or reset_token.expires_at <= now
        ):
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                "Jeton de réinitialisation invalide ou expiré.",
            )

        password_hash = await hash_password(data.password)
        updated_user_id = await db.scalar(
            update(User)
            .where(User.id == user.id, User.is_active.is_(True))
            .values(
                hashed_password=password_hash,
                auth_version=User.auth_version + 1,
            )
            .returning(User.id)
        )
        if updated_user_id is None:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                "Jeton de réinitialisation invalide ou expiré.",
            )

        reset_token.used_at = now
        await db.execute(
            update(PasswordResetToken)
            .where(
                PasswordResetToken.user_id == user.id,
                PasswordResetToken.id != reset_token.id,
                PasswordResetToken.used_at.is_(None),
            )
            .values(used_at=now)
        )
        await db.commit()
    except Exception:
        await db.rollback()
        raise
    return {"message": "Mot de passe réinitialisé."}
