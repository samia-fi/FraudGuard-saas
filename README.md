# FraudGuard — Backend API

API REST asynchrone de détection de fraude bancaire en temps réel (< 100 ms), conçue selon une architecture SaaS multi-tenant.

## Architecture technique

- **Framework Web** : FastAPI (Python 3.11+, validation stricte via Pydantic v2)
- **Base de données relationnelle** : PostgreSQL 16 (SQLAlchemy asynchrone, migrations gérées par Alembic)
- **Cache & Rate Limiting** : Redis 7 (quotas journaliers par plan d'abonnement, mise en cache des règles métier et des clés API)
- **Machine Learning** : inférence avec Random Forest et StandardScaler, chargés depuis `ai/saved_models/`.
- **Conteneurisation** : Docker & Docker Compose

### Organisation du code

```text
fraudguard-backend/
├── app/
│   ├── models/          # Modèles ORM SQLAlchemy (isolation multi-tenant par organization_id)
│   ├── schemas/         # Schémas de validation et sérialisation Pydantic v2
│   ├── routers/         # Endpoints REST (Auth, Users, API Keys, Scoring, RiskConfig, Reviews, Dashboard, Admin)
│   ├── services/        # Logique métier (règles, inférence IA, optimisation des seuils, webhooks HMAC, métriques)
│   ├── config.py        # Gestion de la configuration et des variables d'environnement
│   ├── database.py      # Configuration du pool de connexions PostgreSQL asynchrone
│   ├── redis_client.py  # Client Redis asynchrone
│   ├── security.py      # Hachage bcrypt/SHA-256, gestion JWT et signatures HMAC-SHA256
│   ├── dependencies.py  # Dépendances FastAPI (authentification, contrôle d'accès RBAC)
│   └── main.py          # Initialisation de l'application, middlewares et tâches d'arrière-plan
├── alembic/             # Historique des migrations de base de données
├── seed.py              # Script de génération de données initiales
├── Dockerfile           # Image Docker de l'application FastAPI
└── docker-compose.yml   # Orchestration des services (api, db, redis)
```

## Installation et déploiement local

### Prérequis

- Docker Engine et Docker Compose

### Procédure de lancement

1. **Configuration de l'environnement**
   ```bash
   cp .env.example .env
   ```
   *Note : Modifier `JWT_SECRET_KEY` dans `.env` avant tout déploiement en production.*

2. **Construction et démarrage des conteneurs**
   ```bash
   docker compose up --build -d
   ```

3. **Application des migrations de base de données**
   ```bash
   docker compose exec api alembic upgrade head
   ```

4. **Initialisation des données de test (optionnel)**
   ```bash
   docker compose exec api python seed.py
   ```

5. **Documentation interactive OpenAPI (Swagger UI)**
   Accessible à l'adresse : `http://localhost:8000/docs`

## Comptes et clés d'accès (Environnement de test)

Après exécution de `seed.py`, les identifiants suivants sont disponibles :

| Rôle | Organisation | Plan | Identifiant | Mot de passe |
| :--- | :--- | :--- | :--- | :--- |
| Super-Admin | FraudGuard | - | `admin@fraudguard.ma` | `Admin12345` |
| Propriétaire | Boutique Atlas | PRO | `owner@atlas.ma` | `Demo12345` |
| Responsable Risque | Boutique Atlas | PRO | `risque@atlas.ma` | `Demo12345` |
| Analyste | Boutique Atlas | PRO | `analyste@atlas.ma` | `Demo12345` |
| Propriétaire | Café Médina | GRATUIT | `owner@medina.ma` | `Demo12345` |

- **Clé API (Boutique Atlas - Plan Pro)** : `fg_live_DEMO_atlas_0123456789abcdef0123`
- **Clé API (Café Médina - Plan Gratuit)** : `fg_live_DEMO_medina_0123456789abcdef01`

## Endpoints principaux

| Méthode | Endpoint | Description | Authentification |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/transactions/score` | Évaluation synchrone d'une transaction (< 100 ms) | Header `X-API-Key` |
| `POST` | `/auth/register` | Création d'une organisation et d'un compte propriétaire | Public |
| `POST` | `/auth/login` | Authentification et génération de jeton JWT | Public |
| `GET` | `/reviews` | Consultation de la file de revue manuelle | Bearer JWT |
| `POST` | `/reviews/{id}/decision` | Validation ou rejet manuel d'une transaction | Bearer JWT |
| `GET` | `/risk-config` | Lecture des règles métier, seuils et coûts | Bearer JWT (Admin) |
| `PATCH` | `/risk-config` | Mise à jour des paramètres de risque | Bearer JWT (Admin) |
| `POST` | `/risk-config/recompute-thresholds` | Optimisation des seuils selon la matrice de coûts | Bearer JWT (Admin, Pro) |
| `GET` | `/dashboard` | Indicateurs d'activité, fraude évitée et latences p50/p95 | Bearer JWT (Admin) |
| `GET` | `/admin/organizations` | Administration des organisations et plans | Bearer JWT (Super-Admin) |

## Intégration du modèle Machine Learning

Le service `app/services/ai_service.py` charge les artefacts Random Forest et StandardScaler une seule fois au démarrage. En local, les chemins par défaut pointent vers `ai/saved_models/`. Docker Compose monte ce dossier en lecture seule dans `/app/ai_models/` et définit les deux chemins. L’état IA vaut `model`, `mock` ou `unavailable`; le mock s'active uniquement avec `AI_MODE=mock`.
