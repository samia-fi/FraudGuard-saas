"""Invitation emails via SMTP, with a non-delivering demo mode."""

import logging
from email.message import EmailMessage
from urllib.parse import quote

import aiosmtplib

from app.config import settings
from app.models import UserRole

logger = logging.getLogger(__name__)


def _log_temporary_smtp_failure(stage: str, error: Exception) -> None:
    """TEMPORARY: report safe SMTP diagnostics until the delivery issue is fixed.

    Remove this helper and its call sites after the SMTP failure is diagnosed.
    Never log exception text: SMTP exceptions may contain addresses or protocol data.
    """
    response_code = getattr(error, "code", None)
    if not isinstance(response_code, int) or isinstance(response_code, bool):
        response_code = "unavailable"
    logger.warning(
        "TEMPORARY SMTP diagnostic: stage=%s exception=%s response_code=%s",
        stage,
        type(error).__name__,
        response_code,
    )

LIBELLES_ROLES = {
    UserRole.ADMIN: "Responsable risque (administrateur)",
    UserRole.MEMBER: "Analyste (membre)",
}


def build_invitation_link(token: str) -> str:
    """Construit le lien d'invitation que le collègue va ouvrir."""
    return f"{settings.FRONTEND_URL.rstrip('/')}/accept-invitation?token={quote(token)}"


def password_reset_email_configured() -> bool:
    """Return whether SMTP settings are sufficient for secure reset delivery."""
    has_host = bool(settings.SMTP_HOST and settings.SMTP_HOST.strip())
    has_user = bool(settings.SMTP_USER and settings.SMTP_USER.strip())
    has_password = bool(settings.SMTP_PASSWORD and settings.SMTP_PASSWORD.strip())
    return (
        has_host
        and settings.SMTP_PORT in (465, 587)
        and bool(settings.SMTP_FROM and settings.SMTP_FROM.strip())
        and has_user == has_password
    )


async def send_password_reset_email(to_email: str, token: str) -> bool:
    """Deliver a reset link without logging the token or link."""
    link = f"{settings.FRONTEND_URL.rstrip('/')}/#reset?token={quote(token)}"
    message = EmailMessage()
    message["From"] = settings.SMTP_FROM
    message["To"] = to_email
    message["Subject"] = "Réinitialisation du mot de passe FraudGuard"
    message.set_content(
        "Une demande de réinitialisation du mot de passe a été effectuée "
        "pour votre compte FraudGuard.\n\n"
        f"Pour choisir un nouveau mot de passe, ouvrez ce lien valable "
        f"{settings.PASSWORD_RESET_EXPIRE_MINUTES} minutes :\n{link}\n\n"
        "Si vous n'êtes pas à l'origine de cette demande, ignorez cet e-mail."
    )
    client = None
    stage = "SMTP connection"
    if settings.SMTP_PORT == 465:
        # aiosmtplib performs implicit TLS during connect() on port 465.
        stage = "SMTP connection (implicit TLS)"
    try:
        client = aiosmtplib.SMTP(
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            use_tls=(settings.SMTP_PORT == 465),
            start_tls=False,
            timeout=10,
        )
        await client.connect()

        if settings.SMTP_PORT == 587:
            stage = "TLS/STARTTLS negotiation"
            await client.starttls()

        if settings.SMTP_USER and settings.SMTP_PASSWORD:
            stage = "authentication"
            await client.login(settings.SMTP_USER, settings.SMTP_PASSWORD)

        stage = "message submission"
        await client.send_message(message)

        # Match aiosmtplib.send(), which closes the SMTP session after sending.
        stage = "SMTP connection"
        await client.quit()
        return True
    except Exception as error:
        _log_temporary_smtp_failure(stage, error)
        return False
    finally:
        if client is not None:
            client.close()


async def send_invitation_email(
    to_email: str,
    token: str,
    organization_name: str,
    role: UserRole,
) -> bool:
    """Envoie (ou simule l'envoi de) l'e-mail d'invitation."""
    lien = build_invitation_link(token)

    if not settings.SMTP_HOST:
        logger.info("[DEMO] Invitation generated; SMTP is not configured.")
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
    except Exception:
        logger.error("Invitation email delivery failed.")
        return False
