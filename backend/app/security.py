"""Fonctions de sécurité : mots de passe, JWT, clés d'API, jetons d'invitation et signature
des webhooks."""

import asyncio
import hashlib
import hmac
import secrets
import uuid
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.config import settings


def _hash_password_sync(password: str) -> str:
    """Calcule le hash bcrypt d'un mot de passe (version bloquante, usage interne)."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _verify_password_sync(password: str, hashed_password: str) -> bool:
    """Compare un mot de passe saisi à son hash (version bloquante, usage interne)."""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), hashed_password.encode("utf-8"))
    except ValueError:
        return False


async def hash_password(password: str) -> str:
    """Transforme un mot de passe en hash bcrypt, prêt à être stocké en base."""
    return await asyncio.to_thread(_hash_password_sync, password)


async def verify_password(password: str, hashed_password: str) -> bool:
    """Vérifie si un mot de passe saisi correspond au hash stocké en base."""
    return await asyncio.to_thread(_verify_password_sync, password, hashed_password)


def create_access_token(user_id: uuid.UUID, auth_version: int = 0) -> str:
    """Crée un JWT pour un utilisateur qui vient de se connecter."""
    maintenant = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "auth_version": auth_version,
        "iat": maintenant,
        "exp": maintenant + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    """Vérifie et lit un JWT. Retourne son contenu (dict) ou None s'il est refusé."""
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except jwt.PyJWTError:
        return None
    if "sub" not in payload:
        return None
    return payload


def _sha256(valeur: str) -> str:
    """Calcule l'empreinte SHA-256 d'un texte (64 caractères hexadécimaux)."""
    return hashlib.sha256(valeur.encode("utf-8")).hexdigest()


def generate_api_key() -> tuple[str, str, str]:
    """Génère une nouvelle clé d'API pour un marchand."""
    cle_complete = "fg_live_" + secrets.token_urlsafe(32)
    return cle_complete, cle_complete[:12], hash_api_key(cle_complete)


def hash_api_key(cle: str) -> str:
    """Calcule le hash d'une clé d'API."""
    return _sha256(cle)


def generate_invitation_token() -> tuple[str, str]:
    """Génère un jeton d'invitation pour inviter un collègue par e-mail."""
    jeton = secrets.token_urlsafe(32)
    return jeton, hash_invitation_token(jeton)


def hash_invitation_token(jeton: str) -> str:
    """Calcule le hash d'un jeton d'invitation (pour le comparer à celui en base)."""
    return _sha256(jeton)


def generate_password_reset_token() -> tuple[str, str]:
    """Generate a cryptographically random reset token and its stored hash."""
    token = secrets.token_urlsafe(32)
    return token, hash_password_reset_token(token)


def hash_password_reset_token(token: str) -> str:
    return _sha256(token)


def sign_webhook(secret: str, timestamp: str, body: str) -> str:
    """Calcule la signature HMAC-SHA256 d'un webhook."""
    message = f"{timestamp}.{body}".encode("utf-8")
    return hmac.new(secret.encode("utf-8"), message, hashlib.sha256).hexdigest()


def verify_webhook_signature(secret: str, timestamp: str, body: str, signature: str) -> bool:
    """Vérifie une signature de webhook (le travail que fera le marchand de son côté)."""
    attendue = sign_webhook(secret, timestamp, body)
    return hmac.compare_digest(attendue, signature)
