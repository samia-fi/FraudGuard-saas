"""Routes /auth : inscription, connexion et acceptation d'invitation."""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Invitation, Organization, PlanType, RiskConfig, User, UserRole
from app.schemas.auth import (
    AcceptInvitationRequest,
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.security import (
    create_access_token,
    hash_invitation_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Authentification"])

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
        access_token=create_access_token(utilisateur.id),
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


@router.get("/me", response_model=UserResponse, summary="Qui suis-je ?")
async def me(utilisateur: User = Depends(get_current_user)) -> User:
    """Renvoie les informations de l'utilisateur actuellement connecté."""
    return utilisateur
