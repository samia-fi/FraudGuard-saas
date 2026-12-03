"""Schémas d'inscription, de connexion, d'utilisateurs et d'invitations."""

import uuid
from datetime import datetime
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)

from app.models.user import UserRole


def _normaliser_email(email: str) -> str:
    """Met l'e-mail en minuscules."""
    return email.strip().lower()


def _verifier_mot_de_passe(mot_de_passe: str) -> str:
    """Vérifie la solidité minimale d'un mot de passe."""
    if len(mot_de_passe.encode("utf-8")) > 72:
        raise ValueError("Le mot de passe est trop long (72 octets maximum).")
    if not any(c.isalpha() for c in mot_de_passe):
        raise ValueError("Le mot de passe doit contenir au moins une lettre.")
    if not any(c.isdigit() for c in mot_de_passe):
        raise ValueError("Le mot de passe doit contenir au moins un chiffre.")
    return mot_de_passe


def _verifier_role_invitable(role: UserRole) -> UserRole:
    """Autorise uniquement les rôles ADMIN et MEMBER."""
    if role not in (UserRole.ADMIN, UserRole.MEMBER):
        raise ValueError("Le rôle doit être ADMIN ou MEMBER.")
    return role


EmailNormalise = Annotated[EmailStr, AfterValidator(_normaliser_email)]
MotDePasse = Annotated[
    str,
    StringConstraints(min_length=8, max_length=72),
    AfterValidator(_verifier_mot_de_passe),
]
RoleInvitable = Annotated[UserRole, AfterValidator(_verifier_role_invitable)]


class RegisterRequest(BaseModel):
    """Données envoyées pour créer un compte ET une nouvelle organisation."""
    organization_name: str = Field(
        min_length=2, max_length=255,
        description="Nom de l'entreprise (ex. Boutique Atlas).",
        examples=["Boutique Atlas"],
    )
    full_name: str | None = Field(
        default=None,
        max_length=150,
        description="Nom complet facultatif du propriétaire.",
    )
    email: EmailNormalise = Field(
        description="Adresse e-mail du propriétaire (sert d'identifiant de connexion).",
        examples=["owner@boutique-atlas.ma"],
    )
    password: MotDePasse = Field(
        description="Mot de passe : 8 à 72 caractères, avec au moins une lettre et un chiffre.",
        examples=["MotDePasse123"],
    )


class LoginRequest(BaseModel):
    """Données envoyées pour se connecter."""
    email: EmailNormalise = Field(examples=["owner@boutique-atlas.ma"])
    password: str = Field(min_length=1, max_length=200, examples=["MotDePasse123"])


class TokenResponse(BaseModel):
    """Réponse après une connexion réussie : le jeton JWT."""
    access_token: str = Field(description="Le jeton JWT à renvoyer dans le header Authorization.")
    token_type: str = Field(default="bearer", description="Toujours 'bearer'.")
    expires_in: int = Field(description="Durée de validité du jeton, en secondes.")


class UserResponse(BaseModel):
    """Représentation publique d'un utilisateur, renvoyée par l'API."""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    full_name: str | None = None
    role: UserRole
    organization_id: uuid.UUID | None
    is_active: bool
    created_at: datetime


class MeResponse(UserResponse):
    organization_name: str | None = None


class PasswordResetRequest(BaseModel):
    email: EmailNormalise


class PasswordResetConfirm(BaseModel):
    token: str = Field(min_length=32, max_length=200)
    password: MotDePasse


class UserRoleUpdate(BaseModel):
    """Données pour changer le rôle d'un utilisateur de son organisation."""
    role: RoleInvitable = Field(description="Nouveau rôle : ADMIN ou MEMBER.")


class InvitationCreate(BaseModel):
    """Données pour inviter un collègue par e-mail."""
    email: EmailNormalise = Field(
        description="Adresse e-mail du collègue à inviter.",
        examples=["analyste@boutique-atlas.ma"],
    )
    role: RoleInvitable = Field(
        default=UserRole.MEMBER,
        description="Rôle proposé : ADMIN (responsable risque) ou MEMBER (analyste).",
    )


class InvitationResponse(BaseModel):
    """Informations sur une invitation envoyée."""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    role: UserRole
    expires_at: datetime
    accepted_at: datetime | None


class AcceptInvitationRequest(BaseModel):
    """Données envoyées par le collègue invité pour créer son compte."""
    token: str = Field(
        min_length=10, max_length=200,
        description="Jeton reçu dans le lien de l'e-mail d'invitation.",
    )
    password: MotDePasse = Field(
        description="Mot de passe choisi : 8 à 72 caractères, avec au moins une lettre et un chiffre.",
    )
