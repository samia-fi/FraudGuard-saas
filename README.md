# FraudGuard : Backend

Plateforme **SaaS de détection de fraude bancaire en temps réel**.
Projet de fin de module : *Programmation Avancée (Python)*, ENSAM Casablanca, 2026-2027, équipe n° 5.

Ce dépôt contient la partie **Backend** (API). Le Frontend et le modèle d'IA (scikit-learn) sont développés par les deux autres membres de l'équipe et se branchent sur cette API.

---

## 1. À quoi ça sert ?

Un marchand en ligne envoie **chaque transaction à FraudGuard avant de l'accepter**. En **moins de 100 ms**, la plateforme répond :

| Décision | Signification |
|---|---|
| `ACCEPTED` | Transaction acceptée |
| `REJECTED` | Transaction refusée (par une règle du marchand, ou par l'IA) |
| `MANUAL_REVIEW` | Cas douteux : un analyste du marchand tranche (`LEGITIMATE` ou `FRAUD`) |

Les verdicts des analystes sont enregistrés : ce sont les **étiquettes** qui servent à mesurer et à améliorer le modèle d'IA, et à recalculer les seuils de décision qui minimisent le coût du marchand.

Le produit est vendu par **abonnement** à plusieurs entreprises à la fois (SaaS multi-tenant) :

| | Plan **Gratuit** | Plan **Pro** |
|---|---|---|
| Transactions par jour | 1 000 | 100 000 |
| Seuils de décision | fixes | personnalisables + recalcul automatique |
| Règles métier (montant max, blocklist) | non | oui |
| Webhooks | non | oui |

---

## 2. Architecture

### Les 4 couches (à retenir pour la soutenance)

```
   Client (Frontend / serveur du marchand)
                  │  HTTP + JSON
                  ▼
   ┌───────────────────────────────┐
   │  ROUTERS    (app/routers)     │  la "porte d'entrée" : les URL de l'API
   ├───────────────────────────────┤
   │  SCHEMAS    (app/schemas)     │  le contrôle des formats (Pydantic)
   ├───────────────────────────────┤
   │  SERVICES   (app/services)    │  la logique métier : le "cerveau"
   ├───────────────────────────────┤
   │  MODELS     (app/models)      │  les tables : la "mémoire" (PostgreSQL)
   └───────────────────────────────┘
        │                      │
        ▼                      ▼
   PostgreSQL               Redis
   (stockage durable)       (cache, quotas : très rapide)
```

### Les 3 conteneurs Docker

| Conteneur | Rôle |
|---|---|
| `api` | L'application FastAPI |
| `db` | PostgreSQL 16 : données permanentes |
| `redis` | Redis 7 : cache des clés d'API et des réglages, compteurs de quota |

### Le trajet d'une transaction (`POST /api/v1/transactions/score`)

```
 X-API-Key ──► 0. Clé d'API valide ?            (cache Redis, < 1 ms)
               1. Quota du jour respecté ?       (compteur Redis)  ── sinon 429
               2. Réglages du marchand           (cache Redis)
               3. ÉTAPE 1 : règles métier        (blocklist IP/carte/pays, montant max)
                    └─ une règle s'applique ──► REJECTED (l'IA n'est pas appelée)
               4. ÉTAPE 2 : AIService.predict()  (probabilité de fraude 0..1)
               5. ÉTAPE 3 : décision             (score comparé aux deux seuils)
               6. RÉPONSE au marchand            (décision + score + latence)
               7. Après la réponse : enregistrement en base (tâche d'arrière-plan)
                  └─ si MANUAL_REVIEW : le dossier entre dans la file des analystes
```

```
 0 ───────────── seuil de revue ───────────── seuil de refus ───────────── 1
      ACCEPTED         │       MANUAL_REVIEW        │        REJECTED
```

**Pourquoi moins de 100 ms ?** Tout ce qui est lu l'est dans Redis (mémoire) ; le modèle IA est chargé une seule fois au démarrage ; et l'écriture en base, plus lente, se fait **après** l'envoi de la réponse.

### Le trajet d'une décision de revue (webhook)

```
 Analyste tranche ──► verdict enregistré (étiquette IA) + demande de webhook (même transaction SQL)
                  ──► réponse immédiate à l'analyste
                  ──► en arrière-plan : POST signé (HMAC-SHA256) vers l'URL du marchand
                          échec ? ─► nouvelle tentative dans 1 min, puis 5 min (3 essais max)
```

---

## 3. Arborescence du projet

```
fraudguard-backend/
├── docker-compose.yml        # Lance les 3 conteneurs (api, db, redis)
├── Dockerfile                # Recette de l'image de l'API
├── .env.example              # Modèle de configuration (à copier en .env)
├── requirements.txt          # Bibliothèques Python
├── alembic.ini               # Configuration des migrations
├── seed.py                   # Remplit la base avec des données de démo
├── README.md                 # Ce fichier
│
├── ai_models/                # Déposer ici fraud_model.joblib (modèle de l'équipe IA)
├── alembic/                  # Migrations = historique du schéma de la base
│   ├── env.py
│   ├── script.py.mako
│   └── versions/             # Fichiers de migration (générés)
│
└── app/
    ├── main.py               # Point d'entrée : assemble l'API, démarrage/arrêt
    ├── config.py             # Lit le .env (réglages typés)
    ├── database.py           # Connexion asynchrone à PostgreSQL
    ├── redis_client.py       # Connexion à Redis
    ├── security.py           # bcrypt, JWT, hash des clés d'API, signature HMAC
    ├── dependencies.py       # "Gardiens" des routes : JWT, rôles, clé d'API
    ├── models/               # 9 tables : organization, user, invitation, api_key,
    │                         #   risk_config, blocklist, transaction, review, webhook_delivery
    ├── schemas/              # Formats JSON d'entrée/sortie (Pydantic v2)
    ├── routers/              # Les routes : auth, users, api_keys, scoring,
    │                         #   risk_config, reviews, dashboard, admin
    └── services/             # Logique métier : rate_limit, rules, ai, decision,
                              #   threshold, webhook, email, metrics
```

---

## 4. Prérequis

- **Docker Desktop** (ou Docker + Docker Compose) : <https://www.docker.com/products/docker-desktop>
- **VS Code** (ou un autre éditeur) pour lire et modifier le code
- Aucune installation de Python, PostgreSQL ou Redis n'est nécessaire : tout tourne dans Docker.

---

## 5. Lancer le projet (première fois)

Toutes les commandes se tapent **dans le dossier `fraudguard-backend`**, dans un terminal.

### Étape 1 : créer le fichier de configuration

```bash
cp .env.example .env          # sous Windows PowerShell : copy .env.example .env
```

Ouvrez `.env` et remplacez au minimum `JWT_SECRET_KEY` par une longue chaîne aléatoire :

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

> Le fichier `.env` contient des secrets : il ne doit **jamais** être envoyé sur GitHub (déjà exclu par `.gitignore`).

### Étape 2 : démarrer les conteneurs

```bash
docker compose up --build -d
```

Au premier lancement, Docker télécharge les images (quelques minutes). Vérifiez que tout tourne :

```bash
docker compose ps
```

Puis ouvrez <http://localhost:8000/health> : vous devez voir `"status": "ok"`.
(`"ai_mock": true` est normal tant que le modèle de l'équipe IA n'est pas déposé : voir section 11.)

### Étape 3 : créer les tables (migration Alembic)

La base est vide : il faut créer les tables. **La première fois**, on génère d'abord le fichier de migration à partir de nos modèles, puis on l'applique :

```bash
docker compose exec api alembic revision --autogenerate -m "creation initiale des tables"
docker compose exec api alembic upgrade head
```

Vérifiez dans `alembic/versions/` qu'un fichier a été créé et qu'il contient bien les **9 tables** (`organizations`, `users`, `invitations`, `api_keys`, `risk_configs`, `blocklist_entries`, `transactions`, `reviews`, `webhook_deliveries`). **Ajoutez ce fichier à Git** pour que vos coéquipières l'obtiennent aussi.

> Ensuite, `alembic upgrade head` s'exécute automatiquement à chaque démarrage (voir `docker-compose.yml`). Les coéquipières qui récupèrent le projet n'ont **pas** à regénérer la migration : elles font seulement les étapes 1 et 2.

### Étape 4 : charger les données de démonstration

```bash
docker compose exec api python seed.py
```

Le script affiche les comptes et les clés d'API de démonstration (voir section 6). Pour tout effacer et recommencer : `docker compose exec api python seed.py --reset`.

### Étape 5 : ouvrir Swagger

<http://localhost:8000/docs> : la documentation **interactive** de l'API. Chaque route peut être testée directement dans le navigateur.

---

## 6. Données de démonstration (`seed.py`)

| Compte | E-mail | Mot de passe |
|---|---|---|
| Super-admin (équipe FraudGuard) | `admin@fraudguard.ma` | `Admin12345` |
| Atlas : Propriétaire | `owner@atlas.ma` | `Demo12345` |
| Atlas : Responsable risque (ADMIN) | `risque@atlas.ma` | `Demo12345` |
| Atlas : Analyste (MEMBER) | `analyste@atlas.ma` | `Demo12345` |
| Médina : Propriétaire | `owner@medina.ma` | `Demo12345` |
| Médina : Analyste | `analyste@medina.ma` | `Demo12345` |

| Organisation | Plan | Clé d'API (header `X-API-Key`) |
|---|---|---|
| **Boutique Atlas** | Pro | `fg_live_DEMO_atlas_0123456789abcdef0123` |
| **Café Médina** | Gratuit | `fg_live_DEMO_medina_0123456789abcdef01` |

Atlas contient environ **2 500 transactions** sur 14 jours, une **file de 12 revues en attente**, plus de 100 revues déjà tranchées (de quoi utiliser le recalcul des seuils), une liste de blocage (IP `203.0.113.7`, pays `KP`, une carte) et une **invitation en attente** pour `nouveau@atlas.ma` (jeton `demo-invitation-atlas-2026`).

> Ces identifiants sont **publics et réservés à la démonstration** : ne les utilisez jamais en production. Les données sont synthétiques ; le taux de fraude y est volontairement gonflé (la réalité est de 0,17 %).

---

## 7. Tester l'API dans Swagger (pas à pas)

Il y a **deux façons de s'authentifier**, avec deux boutons *Authorize* distincts en haut de `/docs` :

- **Utilisateur** (tableau de bord) : jeton JWT, obtenu par `POST /auth/login`.
- **Marchand** (notation) : clé d'API dans `X-API-Key`.

### A. Se connecter comme Responsable risque

1. `POST /auth/login` → *Try it out* avec :
   ```json
   { "email": "risque@atlas.ma", "password": "Demo12345" }
   ```
2. Copiez la valeur de `access_token` de la réponse.
3. Cliquez sur **Authorize** (cadenas), dans la section *HTTPBearer*, collez le jeton **seul** (sans le mot « Bearer »), puis *Authorize*.
4. Testez `GET /auth/me` (vous devez voir votre rôle `ADMIN`), puis `GET /dashboard` et `GET /risk-config`.

### B. Noter une transaction (comme le serveur d'un marchand)

1. **Authorize**, section *APIKeyHeader* : collez `fg_live_DEMO_atlas_0123456789abcdef0123`.
2. `POST /api/v1/transactions/score` : l'exemple pré-rempli donne un score très bas, donc `ACCEPTED`.
3. Essayez ces cas (changez `external_id` à chaque essai) :

**Cas « douteux » → `MANUAL_REVIEW`** (score ≈ 0,57) : remplacez `features` par
```json
{
  "Time": 0, "V1": 0, "V2": 0, "V3": 0, "V4": 3, "V5": 0,
  "V6": 0, "V7": 0, "V8": 0, "V9": 0, "V10": -4, "V11": 3,
  "V12": -5, "V13": 0, "V14": -6, "V15": 0, "V16": 0, "V17": -4,
  "V18": 0, "V19": 0, "V20": 0, "V21": 0, "V22": 0, "V23": 0,
  "V24": 0, "V25": 0, "V26": 0, "V27": 0, "V28": 0, "Amount": 100
}
```

**Cas « fraude évidente » → `REJECTED`** (score ≈ 0,97) : remplacez `features` par
```json
{
  "Time": 0, "V1": 0, "V2": 0, "V3": 0, "V4": 4, "V5": 0,
  "V6": 0, "V7": 0, "V8": 0, "V9": 0, "V10": -6, "V11": 4,
  "V12": -8, "V13": 0, "V14": -8, "V15": 0, "V16": 0, "V17": -6,
  "V18": 0, "V19": 0, "V20": 0, "V21": 0, "V22": 0, "V23": 0,
  "V24": 0, "V25": 0, "V26": 0, "V27": 0, "V28": 0, "Amount": 900
}
```

**Refus par règle (sans appel à l'IA)** : reprenez l'exemple par défaut, puis
- ajoutez `"ip_address": "203.0.113.7"` → `RULE_BLOCKLIST_IP`
- ajoutez `"country": "KP"` → `RULE_BLOCKLIST_COUNTRY`
- mettez `"Amount": 7500` dans `features` → `RULE_MAX_AMOUNT`

Dans chaque réponse, regardez `decision`, `fraud_score` (`null` si une règle a refusé avant l'IA), `reason` et `latency_ms`.

### C. Traiter la file de revue (comme un analyste)

1. `POST /auth/login` avec `analyste@atlas.ma`, puis *Authorize* avec ce nouveau jeton.
2. `GET /reviews` : la file des dossiers à traiter (la transaction « douteuse » de l'étape B y figure).
3. Copiez un `review_id`, puis `POST /reviews/{review_id}/decision` :
   ```json
   { "verdict": "FRAUD", "comment": "Plusieurs achats en quelques minutes avec la même carte." }
   ```
4. Refaites la même requête : erreur **409** (déjà tranché). Le verdict est enregistré : c'est l'étiquette pour l'IA.

### D. Tester un webhook (plan Pro)

1. Allez sur <https://webhook.site> et copiez votre URL unique.
2. Connecté en `risque@atlas.ma`, faites `PATCH /risk-config` avec `{ "webhook_url": "https://webhook.site/votre-id" }`.
3. Tranchez un nouveau dossier (étape C) : la requête arrive sur webhook.site avec les headers `X-FraudGuard-Signature`, `X-FraudGuard-Timestamp`, etc.
4. Pour voir les **nouvelles tentatives** : mettez une URL invalide, tranchez un dossier, puis suivez `docker compose logs -f api` (reprise à 1 min, puis 5 min, abandon à la 3e tentative).

**Vérifier la signature côté marchand** (exemple Python) :

```python
import hmac, hashlib

def verifier(secret: str, timestamp: str, corps_brut: str, signature_header: str) -> bool:
    # Le header vaut "sha256=<hex>" ; le message signé est "timestamp.corps"
    attendue = hmac.new(secret.encode(), f"{timestamp}.{corps_brut}".encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest("sha256=" + attendue, signature_header)
```
Le `secret` est le champ `webhook_secret` renvoyé par `GET /risk-config`.

### E. Régler les coûts et recalculer les seuils (plan Pro)

1. `PATCH /risk-config` avec `{ "review_cost": 5, "false_reject_loss_ratio": 0.1 }`.
2. `POST /risk-config/recompute-thresholds` avec un corps vide : **simulation**. La réponse compare le coût avec les seuils actuels et avec les seuils optimaux.
3. Avec `{ "apply": true }` : les nouveaux seuils sont enregistrés et pris en compte aussitôt.

### F. Plan Gratuit et quota

- Avec la clé de Médina (plan Gratuit), la blocklist et le montant maximum ne s'appliquent pas, et les seuils sont fixes.
- Connecté en `owner@medina.ma`, `PATCH /risk-config` avec `{ "max_amount": 100 }` → **403** (réservé au plan Pro).
- Pour voir l'erreur **429** (quota dépassé) : mettez `FREE_DAILY_LIMIT=3` dans `.env`, relancez `docker compose up -d`, puis notez 4 transactions avec la clé de Médina. Le header `Retry-After` indique quand le compteur repart (minuit UTC).

### G. Vue Super-admin

Connecté en `admin@fraudguard.ma` : `GET /admin/organizations`, puis `PATCH /admin/organizations/{id}/plan` avec `{ "plan": "PRO" }` pour faire passer Médina en Pro. Le changement est immédiat.

### H. Inviter un collègue

1. Connecté en `risque@atlas.ma` : `POST /users/invitations` avec `{ "email": "collegue@atlas.ma", "role": "MEMBER" }`.
2. Sans serveur SMTP, le lien d'invitation s'affiche dans les logs : `docker compose logs api | grep DÉMO`.
3. `POST /auth/accept-invitation` avec le jeton du lien et un mot de passe (essayez aussi le jeton de démo `demo-invitation-atlas-2026`).

---

## 8. Scénario de démonstration conseillé pour la soutenance (≈ 8 min)

1. **Contexte** (1 min) : le problème (fraude rare, 0,17 %, contrainte de 100 ms, coûts asymétriques).
2. **Architecture** (1 min) : les 4 couches et le schéma du trajet d'une transaction (section 2).
3. **Notation en direct** (2 min) : une transaction normale, une douteuse, une fraude, un refus par règle ; montrer `latency_ms`.
4. **Revue manuelle** (1 min) : l'analyste tranche ; expliquer que le verdict devient une étiquette pour l'IA.
5. **Webhook** (1 min) : montrer la requête signée sur webhook.site.
6. **Optimisation des coûts** (1 min) : simulation des seuils optimaux, comparaison des coûts.
7. **SaaS** (1 min) : isolation des organisations, plans, quota (429), vue Super-admin.

**Avant la démo :** `GET /health` (tout est `ok`) et `docker compose exec api python seed.py --reset` pour repartir d'une base propre.

---

## 9. Référence des routes

| Groupe | Route | Accès |
|---|---|---|
| Authentification | `POST /auth/register` · `POST /auth/login` · `POST /auth/accept-invitation` | public |
| | `GET /auth/me` | connecté |
| Utilisateurs | `GET /users` · `POST/GET /users/invitations` · `PATCH /users/{id}/role` | OWNER, ADMIN |
| Clés d'API | `POST/GET /api-keys` · `DELETE /api-keys/{id}` (révocation) | OWNER, ADMIN |
| **Notation** | **`POST /api/v1/transactions/score`** | **clé d'API** |
| Config. risque | `GET/PATCH /risk-config` · `GET/POST/DELETE /risk-config/blocklist` | OWNER, ADMIN (écriture : Pro) |
| | `POST /risk-config/recompute-thresholds` | OWNER, ADMIN, Pro |
| Revue manuelle | `GET /reviews` · `POST /reviews/{id}/decision` | tous les rôles d'une organisation |
| Tableau de bord | `GET /dashboard?days=7` | tous les rôles d'une organisation |
| Super-admin | `GET /admin/organizations` · `PATCH /admin/organizations/{id}/plan` | SUPER_ADMIN |
| Santé | `GET /health` | public |

### Les rôles

| Rôle | Peut faire |
|---|---|
| `SUPER_ADMIN` | Voir les organisations et changer les plans (n'appartient à aucune organisation) |
| `OWNER` | Tout dans son organisation (il ne peut pas être modifié par les autres) |
| `ADMIN` (Responsable risque) | Règles, seuils, coûts, webhook, clés d'API, invitations, revues, tableau de bord |
| `MEMBER` (Analyste) | File de revue et tableau de bord uniquement |

### Codes d'erreur à connaître

| Code | Signification |
|---|---|
| 401 | Non authentifié (jeton ou clé d'API manquant/invalide) |
| 403 | Authentifié, mais rôle ou plan insuffisant |
| 404 | Introuvable (ou appartient à une autre organisation) |
| 409 | Conflit (e-mail déjà utilisé, dossier déjà tranché...) |
| 422 | Données invalides (détail dans la réponse) |
| 429 | Quota journalier dépassé |

---

## 10. Sécurité : ce qui est en place

- **Isolation multi-tenant** : chaque requête SQL est filtrée par `organization_id` ; une ressource d'une autre organisation renvoie 404.
- **Mots de passe** : jamais en clair, hash **bcrypt** (volontairement lent).
- **Clés d'API** : seul leur hash **SHA-256** est stocké ; la clé complète n'est montrée qu'une fois, à sa création. Révocation immédiate (cache Redis vidé).
- **JWT** : signé, expirant ; le rôle est relu en base à chaque requête (un changement est immédiat).
- **Invitations** : jeton aléatoire, stocké hashé, à usage unique, expirant.
- **Login** : message d'erreur unique et temps de réponse constant, pour ne pas révéler quels e-mails ont un compte.
- **Webhooks** : signature **HMAC-SHA256** avec horodatage (anti-rejeu), redirections non suivies.
- **Données bancaires** : le schéma refuse un numéro de carte en clair (seuls les hash sont acceptés).
- **Escalade de privilèges** : on ne peut pas modifier son propre rôle ni celui du propriétaire ; seul le propriétaire modifie un administrateur.

---

## 11. Brancher le modèle d'IA (pour la collègue IA)

Le service `app/services/ai_service.py` charge le modèle au démarrage. Tant qu'il n'y a pas de modèle, il utilise un **mock** réaliste, ce qui permet de tout tester dès maintenant.

**Pour intégrer le vrai modèle :**

1. Déposer le fichier dans **`ai_models/fraud_model.joblib`** (ou changer `AI_MODEL_PATH` dans `.env`).
2. Redémarrer : `docker compose restart api`.
3. Vérifier `GET /health` : `"ai_mock": false` et `"ai_model": "fraud_model.joblib"`. Les logs (`docker compose logs api`) indiquent aussi « Modèle IA chargé ».

**Contrat attendu :**

- Le modèle (ou *Pipeline*) doit avoir une méthode **`predict_proba`** ; la probabilité de **fraude est celle de la classe `1`**.
- Entrée : **30 variables** `Time`, `V1` à `V28`, `Amount`. Si le modèle a été entraîné avec un DataFrame pandas (`feature_names_in_`), c'est **son** ordre de colonnes qui est utilisé ; sinon l'ordre `Time, V1…V28, Amount` (celui du jeu *creditcard*).
- Au chargement, une prédiction de test est faite : un modèle incompatible est détecté tout de suite (erreur dans les logs, et retour au mock).
- Le modèle doit répondre en **quelques millisecondes** (le budget total est de 100 ms) : éviter les modèles trop lourds.
- Version : `scikit-learn==1.6.0` (`requirements.txt`). Un fichier `.joblib` produit avec une autre version peut ne pas se charger : alignez les versions.

**Récupérer les étiquettes pour réentraîner** : table `reviews` (colonne `verdict`) liée à `transactions` (colonnes `features` et `fraud_score`) :

```sql
SELECT t.features, t.amount, r.verdict
FROM reviews r JOIN transactions t ON t.id = r.transaction_id
WHERE r.status = 'DONE';
```
(`docker compose exec db psql -U fraudguard -d fraudguard_db` pour ouvrir une console SQL.)

---

## 12. Informations pour le Frontend

- **URL de l'API** : `http://localhost:8000` ; documentation OpenAPI JSON : `/openapi.json`.
- **CORS** : autorisé pour `FRONTEND_URL` (`.env`), `http://localhost:3000` et `http://localhost:5173`.
- **Connexion** : `POST /auth/login` renvoie `access_token`, à envoyer ensuite dans chaque requête : `Authorization: Bearer <access_token>`.
- **Menus selon le rôle** : appeler `GET /auth/me` après la connexion et lire `role`.
- **Listes** : `GET /reviews` est paginé (`limit`, `offset`, `total`).
- **Après un changement de plan ou de config**, les effets sont immédiats.

---

## 13. Commandes utiles

```bash
docker compose up --build -d          # démarrer (ou redémarrer après un changement de dépendances)
docker compose logs -f api            # suivre les logs de l'API
docker compose restart api            # redémarrer l'API (ex. après .env ou ajout du modèle IA)
docker compose down                   # arrêter (les données sont conservées)
docker compose down -v                # arrêter ET effacer la base (repartir de zéro)

docker compose exec api alembic revision --autogenerate -m "description"   # nouvelle migration
docker compose exec api alembic upgrade head                               # appliquer les migrations
docker compose exec api python seed.py --reset                             # recréer les données de démo
docker compose exec db psql -U fraudguard -d fraudguard_db                 # console SQL
docker compose exec redis redis-cli                                        # console Redis
```

Le code est monté dans le conteneur : **chaque modification d'un fichier `.py` redémarre automatiquement l'API** (`--reload`).

---

## 14. Dépannage

| Problème | Cause probable et solution |
|---|---|
| `relation "..." does not exist` | Les migrations n'ont pas été appliquées : `docker compose exec api alembic upgrade head` |
| La migration générée est vide (`pass`) | Les modèles ne sont pas vus : vérifier `app/models/__init__.py` et relancer la génération |
| `password authentication failed` | Le mot de passe du `.env` a changé après la création de la base : `docker compose down -v`, puis `up` |
| `port is already allocated` (5432, 6379 ou 8000) | Un autre programme utilise le port : l'arrêter, ou changer le port à gauche du `:` dans `docker-compose.yml` |
| L'API ne démarre pas, `Field required` | Il manque une variable obligatoire dans `.env` (`JWT_SECRET_KEY`...) |
| 401 sur `/score` | Clé d'API absente, mal copiée ou révoquée ; vérifier le bouton *Authorize* (section *APIKeyHeader*) |
| 401 sur les autres routes | Jeton absent ou expiré (1 h) : se reconnecter ; coller le jeton **sans** « Bearer » |
| `ai_mock` reste `true` | Fichier absent ou incompatible : lire les logs (`docker compose logs api | grep -i "modèle"`) |
| Les liens d'invitation n'apparaissent pas | `docker compose logs api | grep DÉMO` (mode démo : `SMTP_HOST` vide) |
| Fichier de migration créé en `root` (Linux) | `sudo chown -R $USER alembic/versions` |

---

## 15. Limites connues et pistes d'amélioration

À présenter honnêtement à la soutenance :

- **Estimation des seuils** : le recalcul s'appuie uniquement sur les transactions passées en revue (seules étiquetées). C'est une estimation, d'autant plus précise que les analystes traitent de dossiers (minimum 50 dossiers dont 5 fraudes).
- **« Fraude évitée »** est une estimation : montants refusés + fraudes confirmées en revue.
- **Écriture après la réponse** : en cas de panne de la base à cet instant précis, la transaction ne serait pas enregistrée (l'erreur est journalisée). C'est le prix de la latence.
- **Pas de limite de tentatives sur `/auth/login`** : un compteur Redis serait simple à ajouter.
- **Webhooks** : pas de blocage des adresses internes (protection SSRF) à renforcer en production ; reprises toutes les 30 s via une boucle interne (pas de file dédiée type Celery, volontairement, pour rester simple).
- **Pas d'idempotence** sur `external_id` : une même transaction envoyée deux fois est comptée deux fois.
- **Pas de tests automatisés** (pytest) fournis : piste naturelle pour la suite.
- **Pas de paiement** : le plan est changé par le Super-admin (`/admin`).
- **Latence** mesurée à partir du début de la route (la vérification de la clé d'API, < 1 ms, n'est pas comptée).
- Mode développement (`--reload`) : à retirer pour une vraie production.

---

## 16. Questions probables à la soutenance

- **Pourquoi FastAPI ?** Asynchrone (beaucoup de requêtes simultanées), typage Pydantic, documentation Swagger automatique.
- **Comment tenez-vous les 100 ms ?** Cache Redis (clé d'API, réglages), modèle chargé une seule fois, règles avant l'IA, enregistrement en base après la réponse.
- **Comment isolez-vous les organisations ?** Chaque table porte `organization_id`, filtré dans chaque requête ; une ressource étrangère renvoie 404.
- **Pourquoi bcrypt pour les mots de passe et SHA-256 pour les clés d'API ?** Un mot de passe humain est faible : il faut un hash lent. Une clé d'API est longue et aléatoire : un hash rapide suffit, et sa vérification a lieu à chaque transaction.
- **Pourquoi des règles avant l'IA ?** Instantanées, gratuites, et elles garantissent au marchand un contrôle absolu (« jamais ce pays »).
- **Comment sont choisis les seuils ?** En minimisant le coût total : fraude acceptée = son montant, revue = forfait, refus à tort = part du montant (`threshold_service.py`).
- **Que se passe-t-il si l'IA tombe en panne ?** La transaction part en revue manuelle (`AI_UNAVAILABLE`) : ni acceptée ni refusée à l'aveugle.
- **Que se passe-t-il si le serveur du marchand est en panne ?** Le webhook est réessayé (1 min, 5 min) ; l'échéance est en base, donc rien n'est perdu même si notre serveur redémarre.
- **Pourquoi Alembic ?** Il versionne le schéma de la base comme Git versionne le code.

---

## 17. Données et licence

Le jeu de données de référence pour l'IA est *creditcard* (OpenML 1597) : 284 807 transactions dont 492 fraudes, source ULB et Worldline, citation : Dal Pozzolo et al., CIDM 2015. Vérifiez la licence de la copie téléchargée. Ce dépôt ne contient **aucune donnée réelle** : `seed.py` génère des données synthétiques.
