"""
Fichier : inference_service.py

Rôle :
Ce fichier fournit le service d'inférence permettant d'utiliser
le modèle de Machine Learning après son entraînement.

Objectifs :
- Charger le modèle Random Forest sauvegardé.
- Charger le StandardScaler correspondant.
- Recevoir les caractéristiques d'une nouvelle transaction.
- Vérifier la validité des données reçues.
- Calculer la probabilité de fraude.
- Retourner une décision selon les seuils configurés.

Décisions possibles :
- ACCEPT : transaction acceptée.
- REVIEW : transaction nécessitant une vérification.
- REFUSE : transaction refusée selon le seuil défini.

Bibliothèques principales :
- Joblib : chargement des objets sauvegardés.
- NumPy et Pandas : préparation et validation des données.
- Scikit-learn : utilisation du modèle et du scaler.

Ce service constitue l'interface entre le modèle entraîné
et les futures applications qui souhaitent utiliser ses prédictions.
"""

import joblib
import numpy as np
import pandas as pd

from pathlib import Path


# ============================================================
# 1. Configuration des chemins
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = BASE_DIR / "saved_models" / "random_forest_final.joblib"
SCALER_PATH = BASE_DIR / "saved_models" / "standard_scaler.joblib"


# ============================================================
# 2. Chargement du modèle et du scaler
# ============================================================

# Chargement du modèle Random Forest final.
model = joblib.load(MODEL_PATH)

# Chargement du StandardScaler utilisé pendant l'entraînement final.
scaler = joblib.load(SCALER_PATH)

# Récupération automatique de l'ordre des variables utilisé
# pendant l'entraînement du modèle.
FEATURE_NAMES = list(model.feature_names_in_)


# ============================================================
# 3. Configuration des seuils de décision
# ============================================================

# Seuils optimisés sur le jeu de validation.
THRESHOLD_REVIEW = 0.29
THRESHOLD_REFUSE = 0.69


# ============================================================
# 4. Fonction principale de prédiction
# ============================================================

def predict_transaction(transaction: dict) -> dict:
    """
    Calcule la probabilité de fraude d'une transaction
    et retourne une décision : ACCEPT, REVIEW ou REFUSE.

    Paramètre :
        transaction : dictionnaire contenant les 30 variables
                      nécessaires au modèle.

    Retour :
        Dictionnaire contenant la probabilité et la décision.
    """

    # Vérifier que toutes les variables nécessaires sont présentes.
    missing_features = [
        feature for feature in FEATURE_NAMES
        if feature not in transaction
    ]

    if missing_features:
        raise ValueError(
            f"Variables manquantes : {missing_features}"
        )

    # Construire un DataFrame en respectant exactement
    # l'ordre des variables utilisé pendant l'entraînement.
    transaction_df = pd.DataFrame(
        [[transaction[feature] for feature in FEATURE_NAMES]],
        columns=FEATURE_NAMES
    )

    # Vérifier que les données sont numériques et finies.
    if not np.isfinite(transaction_df.to_numpy(dtype=float)).all():
        raise ValueError(
            "La transaction contient des valeurs invalides."
        )

    # Appliquer la normalisation avec le scaler final.
    transaction_scaled = pd.DataFrame(
        scaler.transform(transaction_df),
        columns=FEATURE_NAMES
    )

    # Calculer la probabilité de fraude.
    fraud_probability = float(
        model.predict_proba(transaction_scaled)[0, 1]
    )

    # Déterminer la décision selon les seuils optimisés.
    if fraud_probability < THRESHOLD_REVIEW:
        decision = "ACCEPT"

    elif fraud_probability < THRESHOLD_REFUSE:
        decision = "REVIEW"

    else:
        decision = "REFUSE"

    # Retourner les résultats au Backend.
    return {
        "fraud_probability": round(fraud_probability, 6),
        "decision": decision
    }