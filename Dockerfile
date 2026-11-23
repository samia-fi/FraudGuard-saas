# ============================================================
# Dockerfile : la "recette" pour construire l'image de l'API
# ------------------------------------------------------------
# Une image Docker est comme une boîte contenant Python, nos
# bibliothèques et notre code. Ainsi, le projet fonctionne à
# l'identique sur n'importe quel ordinateur (pas de "chez moi
# ça marche").
# ============================================================

# 1) Point de départ : une version légère de Python 3.11
FROM python:3.11-slim

# 2) Variables d'environnement Python
#    - PYTHONDONTWRITEBYTECODE : évite de créer des fichiers .pyc inutiles
#    - PYTHONUNBUFFERED : affiche les logs immédiatement dans la console Docker
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3) Dossier de travail dans le conteneur : tout le code ira dans /app
WORKDIR /app

# 4) Installation des dépendances EN PREMIER.
#    Astuce : Docker garde en cache cette étape. Tant que requirements.txt
#    ne change pas, il ne réinstalle pas tout à chaque modification du code.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5) Copie du code du projet dans l'image
COPY . .

# 6) Le port que l'API écoute (information, le vrai mapping est dans docker-compose)
EXPOSE 8000

# 7) Commande par défaut : lancer le serveur FastAPI.
#    (docker-compose la remplace pour lancer d'abord les migrations Alembic)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
