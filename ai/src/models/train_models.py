"""
Fichier : train_models.py

Rôle :
Ce fichier est responsable de l'entraînement et de la comparaison
des algorithmes de Machine Learning.

Algorithmes étudiés :
- Logistic Regression.
- Decision Tree.
- Random Forest.
- K-Nearest Neighbors (KNN).

Objectifs :
- Charger les données préparées.
- Entraîner plusieurs algorithmes.
- Comparer leurs performances.
- Identifier le modèle le plus adapté à la détection de fraude.

Bibliothèque principale :
- Scikit-learn : algorithmes de Machine Learning et métriques
  de comparaison.

Résultat :
Après les expériences, Random Forest sans SMOTE a été sélectionné
comme modèle final du projet FraudGuard.
"""

from pathlib import Path
import time

import joblib
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import (
    RandomForestClassifier,
    ExtraTreesClassifier,
    HistGradientBoostingClassifier
)
from sklearn.neighbors import KNeighborsClassifier

from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    roc_auc_score
)


# ============================================================
# 1. Définir les chemins du projet
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = (
    PROJECT_ROOT / "data" / "processed" / "validation_data.joblib"
)

MODEL_DIR = PROJECT_ROOT / "saved_models"

RESULTS_DIR = PROJECT_ROOT / "data" / "processed"

RESULTS_PATH = RESULTS_DIR / "model_comparison.csv"


# ============================================================
# 2. Charger les données préparées
# ============================================================

print("=" * 65)
print("CHARGEMENT DES DONNEES")
print("=" * 65)

data = joblib.load(DATA_PATH)

# Données d'entraînement originales
X_train_original = data["X_train_original"]
y_train_original = data["y_train_original"]

# Données d'entraînement après SMOTE
X_train_smote = data["X_train_smote"]
y_train_smote = data["y_train_smote"]

# Données de validation
X_validation = data["X_validation"]
y_validation = data["y_validation"]

print("\nDimensions des données :")
print("Train original :", X_train_original.shape)
print("Train SMOTE    :", X_train_smote.shape)
print("Validation     :", X_validation.shape)


# ============================================================
# 3. Définir les modèles à comparer
# ============================================================

# Les modèles sont configurés avec des paramètres fixes
# afin de rendre les expériences reproductibles.

models = {
    "Logistic Regression": LogisticRegression(
        max_iter=1000,
        class_weight=None,
        random_state=42
    ),

    "Decision Tree": DecisionTreeClassifier(
        max_depth=12,
        random_state=42
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=100,
        max_depth=15,
        n_jobs=-1,
        random_state=42
    ),

    "Extra Trees": ExtraTreesClassifier(
        n_estimators=100,
        max_depth=15,
        n_jobs=-1,
        random_state=42
    ),

    "HistGradientBoosting": HistGradientBoostingClassifier(
        max_iter=100,
        learning_rate=0.1,
        max_leaf_nodes=31,
        random_state=42
    ),

    "KNN": KNeighborsClassifier(
        n_neighbors=5,
        n_jobs=-1
    )
}


# ============================================================
# 4. Préparer les expériences
# ============================================================

experiments = [
    (
        "Sans SMOTE",
        X_train_original,
        y_train_original
    ),
    (
        "Avec SMOTE",
        X_train_smote,
        y_train_smote
    )
]

results = []

MODEL_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# 5. Entraîner et évaluer chaque modèle
# ============================================================

for model_name, base_model in models.items():

    for experiment_name, X_train, y_train in experiments:

        print("\n" + "=" * 65)
        print(f"Modèle : {model_name}")
        print(f"Expérience : {experiment_name}")
        print("=" * 65)

        # Créer une nouvelle instance du modèle pour chaque expérience
        from sklearn.base import clone

        model = clone(base_model)

        # ----------------------------------------------------
        # Entraînement
        # ----------------------------------------------------

        start_training = time.perf_counter()

        model.fit(X_train, y_train)

        training_time = time.perf_counter() - start_training

        # ----------------------------------------------------
        # Prédiction des classes
        # ----------------------------------------------------

        start_prediction = time.perf_counter()

        y_pred = model.predict(X_validation)

        prediction_time = time.perf_counter() - start_prediction

        # ----------------------------------------------------
        # Estimation des probabilités de fraude
        # ----------------------------------------------------

        # Les probabilités sont nécessaires pour calculer
        # les métriques et optimiser les seuils plus tard.

        y_proba = model.predict_proba(X_validation)[:, 1]

        # ----------------------------------------------------
        # Calcul des métriques
        # ----------------------------------------------------

        precision = precision_score(
            y_validation,
            y_pred,
            zero_division=0
        )

        recall = recall_score(
            y_validation,
            y_pred,
            zero_division=0
        )

        f1 = f1_score(
            y_validation,
            y_pred,
            zero_division=0
        )

        pr_auc = average_precision_score(
            y_validation,
            y_proba
        )

        roc_auc = roc_auc_score(
            y_validation,
            y_proba
        )

        # Calculer le temps moyen de prédiction par transaction
        average_latency_ms = (
            prediction_time / len(X_validation)
        ) * 1000

        # ----------------------------------------------------
        # Sauvegarder le modèle entraîné
        # ----------------------------------------------------

        model_filename = (
            model_name.lower()
            .replace(" ", "_")
            .replace("-", "_")
        )

        experiment_filename = (
            "smote" if experiment_name == "Avec SMOTE"
            else "original"
        )

        model_path = (
            MODEL_DIR /
            f"{model_filename}_{experiment_filename}.joblib"
        )

        joblib.dump(model, model_path)

        # ----------------------------------------------------
        # Enregistrer les résultats
        # ----------------------------------------------------

        results.append({
            "Modele": model_name,
            "Experience": experiment_name,
            "Precision": precision,
            "Recall": recall,
            "F1_Score": f1,
            "PR_AUC": pr_auc,
            "ROC_AUC": roc_auc,
            "Temps_Entrainement_s": training_time,
            "Temps_Prediction_s": prediction_time,
            "Latence_Moyenne_ms": average_latency_ms,
            "Fichier_Modele": model_path.name
        })

        print(f"Precision : {precision:.4f}")
        print(f"Recall    : {recall:.4f}")
        print(f"F1-score  : {f1:.4f}")
        print(f"PR-AUC    : {pr_auc:.4f}")
        print(f"ROC-AUC   : {roc_auc:.4f}")

        print(f"Temps entraînement : {training_time:.3f} s")
        print(f"Temps prédiction   : {prediction_time:.3f} s")
        print(f"Latence moyenne    : {average_latency_ms:.6f} ms")

        print(f"Modèle sauvegardé : {model_path.name}")


# ============================================================
# 6. Construire le tableau comparatif
# ============================================================

results_df = pd.DataFrame(results)

# Trier les résultats selon PR-AUC
results_df = results_df.sort_values(
    by="PR_AUC",
    ascending=False
)

# Sauvegarder les résultats au format CSV
results_df.to_csv(RESULTS_PATH, index=False)

print("\n" + "=" * 65)
print("TABLEAU COMPARATIF FINAL")
print("=" * 65)

columns_to_display = [
    "Modele",
    "Experience",
    "Precision",
    "Recall",
    "F1_Score",
    "PR_AUC",
    "ROC_AUC",
    "Temps_Entrainement_s",
    "Latence_Moyenne_ms"
]

print(
    results_df[columns_to_display]
    .to_string(index=False)
)

print("\nRésultats sauvegardés :")
print("data/processed/model_comparison.csv")

print("\nTous les modèles ont été entraînés avec succès !")
