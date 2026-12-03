"""Point d'entrée de l'API : assemble les routes, le CORS et le cycle de démarrage/arrêt."""

import asyncio
import contextlib
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy import text

from app.config import settings
from app.database import AsyncSessionLocal, engine
from app.redis_client import close_redis, redis_client
from app.routers import (
    admin,
    api_keys,
    auth,
    dashboard,
    reviews,
    risk_config,
    scoring,
    transactions,
    users,
)
from app.services.ai_service import ai_service
from app.services.webhook_service import retry_pending_webhooks_loop

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Code exécuté UNE fois au démarrage, puis UNE fois à l'arrêt."""
    ai_service.load()
    logger.info(
        "État IA : %s (modèle : %s)", ai_service.status, ai_service.model_name
    )

    boucle_webhooks = asyncio.create_task(retry_pending_webhooks_loop())

    yield

    boucle_webhooks.cancel()
    with contextlib.suppress(asyncio.CancelledError):
        await boucle_webhooks
    await close_redis()
    await engine.dispose()


TAGS_METADATA = [
    {"name": "Authentification", "description": "Inscription, connexion, invitation acceptée."},
    {"name": "Utilisateurs", "description": "Équipe de l'organisation : membres, invitations, rôles."},
    {"name": "Clés d'API", "description": "Clés utilisées par le serveur du marchand pour appeler la notation."},
    {"name": "Notation", "description": "Cœur du produit : décision sur une transaction en moins de 100 ms."},
    {"name": "Transactions", "description": "Consultation paginée des transactions de l'organisation."},
    {"name": "Configuration risque", "description": "Règles, seuils, coûts, liste de blocage, webhook."},
    {"name": "Revue manuelle", "description": "File de travail des analystes ; leurs verdicts servent d'étiquettes pour l'IA."},
    {"name": "Tableau de bord", "description": "Volume, taux de refus, fraude évitée, latences p50 et p95."},
    {"name": "Super-admin", "description": "Vue réservée à l'équipe FraudGuard : organisations et plans."},
    {"name": "Santé", "description": "Vérification que le service fonctionne."},
]

app = FastAPI(
    title="FraudGuard API",
    description=(
        "Plateforme SaaS de détection de fraude bancaire en temps réel.\n\n"
        "**Deux façons de s'authentifier** (bouton *Authorize*) :\n"
        "- **Utilisateur** (tableau de bord) : jeton JWT obtenu via `POST /auth/login`.\n"
        "- **Marchand** (notation) : clé d'API dans le header `X-API-Key`."
    ),
    version="1.0.0",
    lifespan=lifespan,
    openapi_tags=TAGS_METADATA,
)

origines_autorisees = {
    settings.FRONTEND_URL.rstrip("/"),
    "http://localhost:3000",
    "http://localhost:5173",
}
app.add_middleware(
    CORSMiddleware,
    allow_origins=sorted(origines_autorisees),
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(api_keys.router)
app.include_router(scoring.router)
app.include_router(transactions.router)
app.include_router(risk_config.router)
app.include_router(reviews.router)
app.include_router(dashboard.router)
app.include_router(admin.router)


@app.get("/", include_in_schema=False)
async def racine() -> RedirectResponse:
    """Redirige la page d'accueil vers la documentation Swagger."""
    return RedirectResponse(url="/docs")


@app.get("/health", tags=["Santé"], summary="État du service")
async def sante() -> JSONResponse:
    """Vérifie que l'API, PostgreSQL et Redis répondent, et indique le mode de l'IA."""
    etat = {
        "database": "ok",
        "redis": "ok",
        "ai_model": ai_service.model_name,
        "ai_mock": ai_service.is_mock,
        "ai_status": ai_service.status,
        "ai_ready": ai_service.is_ready,
    }

    try:
        async with AsyncSessionLocal() as db:
            await db.execute(text("SELECT 1"))
    except Exception:
        etat["database"] = "erreur"

    try:
        await redis_client.ping()
    except Exception:
        etat["redis"] = "erreur"

    tout_va_bien = (
        etat["database"] == "ok"
        and etat["redis"] == "ok"
        and ai_service.is_ready
    )
    etat["status"] = "ok" if tout_va_bien else "degrade"
    return JSONResponse(status_code=200 if tout_va_bien else 503, content=etat)
