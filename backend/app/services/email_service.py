"""Envoi des e-mails d'invitation (SMTP, ou lien affiché dans les logs en mode démo)."""

import logging
from email.message import EmailMessage
from urllib.parse import quote

import aiosmtplib

from app.config import settings
from app.models import UserRole

logger = logging.getLogger(__name__)

LIBELLES_ROLES = {
    UserRole.ADMIN: "Responsable risque (administrateur)",
    UserRole.MEMBER: "Analyste (membre)",
}


def build_invitation_link(token: str) -> str:
    """Construit le lien d'invitation que le collègue va ouvrir."""
    return f"{settings.FRONTEND_URL.rstrip('/')}/accept-invitation?token={quote(token)}"


async def send_invitation_email(
    to_email: str,
    token: str,
    organization_name: str,
    role: UserRole,
) -> bool:
    """Envoie (ou simule l'envoi de) l'e-mail d'invitation."""
    lien = build_invitation_link(token)

    if not settings.SMTP_HOST:
        logger.info("[MODE DÉMO] Invitation pour %s -> lien : %s", to_email, lien)
        return True

    libelle_role = LIBELLES_ROLES.get(role, role.value)
    message = EmailMessage()
    message["From"] = settings.SMTP_FROM
    message["To"] = to_email
    message["Subject"] = f"Invitation à rejoindre {organization_name} sur FraudGuard"
    message.set_content(
        f"Bonjour,\n\n"
        f"Vous êtes invité(e) à rejoindre l'organisation « {organization_name} » "
        f"sur FraudGuard, avec le rôle : {libelle_role}.\n\n"
        f"Pour créer votre compte, ouvrez ce lien :\n{lien}\n\n"
        f"Ce lien est valable {settings.INVITATION_EXPIRE_HOURS} heures. "
        f"Si vous n'attendiez pas cette invitation, ignorez simplement ce message.\n\n"
        f"L'équipe FraudGuard"
    )

    try:
        await aiosmtplib.send(
            message,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER or None,
            password=settings.SMTP_PASSWORD or None,
            use_tls=(settings.SMTP_PORT == 465),
            start_tls=(settings.SMTP_PORT == 587),
            timeout=10,
        )
        return True
    except Exception as erreur:
        logger.error("Échec de l'envoi de l'invitation à %s : %s", to_email, erreur)
        return False
