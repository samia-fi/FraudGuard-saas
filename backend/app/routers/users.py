"""Routes /users : équipe, invitations et rôles."""

import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.dependencies import require_admin
from app.models import Invitation, Organization, User, UserRole
from app.schemas.auth import (
    InvitationCreate,
    InvitationResponse,
    UserResponse,
    UserRoleUpdate,
)
from app.security import generate_invitation_token
from app.services.email_service import send_invitation_email

router = APIRouter(prefix="/users", tags=["Utilisateurs"])


@router.get("", response_model=list[UserResponse], summary="Lister les membres de l'équipe")
async def lister_utilisateurs(
    acteur: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> list[User]:
    """Liste tous les utilisateurs de l'organisation, du plus ancien au plus récent."""
    resultat = await db.execute(
        select(User)
        .where(User.organization_id == acteur.organization_id)
        .order_by(User.created_at)
    )
    return list(resultat.scalars().all())


@router.post(
    "/invitations",
    response_model=InvitationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Inviter un collègue par e-mail",
)
async def inviter_collegue(
    data: InvitationCreate,
    background_tasks: BackgroundTasks,
    acteur: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> Invitation:
    """Invite un collègue à rejoindre l'organisation."""
    existant = await db.execute(select(User.id).where(User.email == data.email))
    if existant.first() is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Un compte existe déjà avec cet e-mail.")

    await db.execute(
        delete(Invitation).where(
            Invitation.organization_id == acteur.organization_id,
            Invitation.email == data.email,
            Invitation.accepted_at.is_(None),
        )
    )

    jeton, jeton_hash = generate_invitation_token()
    invitation = Invitation(
        id=uuid.uuid4(),
        organization_id=acteur.organization_id,
        email=data.email,
        role=data.role,
        token_hash=jeton_hash,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=settings.INVITATION_EXPIRE_HOURS),
        accepted_at=None,
    )
    db.add(invitation)

    resultat = await db.execute(
        select(Organization.name).where(Organization.id == acteur.organization_id)
    )
    nom_organisation = resultat.scalar_one()

    await db.commit()

    background_tasks.add_task(
        send_invitation_email, data.email, jeton, nom_organisation, data.role
    )
    return invitation


@router.get(
    "/invitations",
    response_model=list[InvitationResponse],
    summary="Lister les invitations envoyées",
)
async def lister_invitations(
    acteur: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> list[Invitation]:
    """Liste les invitations de l'organisation (en attente, acceptées ou expirées)."""
    resultat = await db.execute(
        select(Invitation)
        .where(Invitation.organization_id == acteur.organization_id)
        .order_by(Invitation.expires_at.desc())
    )
    return list(resultat.scalars().all())


async def _charger_utilisateur_gerable(
    db: AsyncSession, acteur: User, user_id: uuid.UUID
) -> User:
    """Charge l'utilisateur ciblé en vérifiant que l'acteur a le DROIT de le modifier."""
    resultat = await db.execute(
        select(User).where(
            User.id == user_id,
            User.organization_id == acteur.organization_id,
        )
    )
    cible = resultat.scalar_one_or_none()

    if cible is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Utilisateur introuvable.")
    if cible.id == acteur.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Vous ne pouvez pas modifier votre propre rôle.")
    if cible.role == UserRole.OWNER:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Le rôle du propriétaire ne peut pas être modifié.")
    if cible.role == UserRole.ADMIN and acteur.role != UserRole.OWNER:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Seul le propriétaire peut modifier un administrateur.")
    return cible


@router.patch(
    "/{user_id}/role",
    response_model=UserResponse,
    summary="Changer le rôle d'un membre",
)
async def changer_role(
    user_id: uuid.UUID,
    data: UserRoleUpdate,
    acteur: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Change le rôle d'un membre : ADMIN (responsable risque) ou MEMBER (analyste)."""
    cible = await _charger_utilisateur_gerable(db, acteur, user_id)
    cible.role = data.role
    await db.commit()
    return cible
