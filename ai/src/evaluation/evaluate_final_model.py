"""
Fichier : evaluate_final_model.py

Rôle :
Ce fichier permet d'évaluer les performances du modèle final
Random Forest sur les données de test.

Métriques calculées :
- Precision : proportion de prédictions positives correctes.
- Recall : capacité à détecter les transactions frauduleuses.
- F1-score : équilibre entre Precision et Recall.
- ROC-AUC : capacité de discrimination du modèle.
- PR-AUC : performance basée sur Precision et Recall.
- Confusion Matrix : répartition des prédictions correctes
  et incorrectes.

Bibliothèques principales :
- Scikit-learn : calcul des métriques.
- Pandas et NumPy : manipulation des résultats.
- Joblib : chargement du modèle sauvegardé.

Cette étape permet de mesurer la capacité du modèle à détecter
les transactions frauduleuses sur des données de test.
"""

# ============================================================
# FRAUDGUARD - EVALUATION FINALE SUR LE JEU DE TEST
# ============================================================

import joblib
import numpy as np
import pandas as pd

from pathlib import Path

from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    classification_report
)


# ------------------------------------------------------------
# 1. DEFINITION DES CHEMINS
# ------------------------------------------------------------

# Déterminer le chemin racine du projet
BASE_DIR = Path(__file__).resolve().parents[2]

# Fichier contenant les données standardisées
DATA_PATH = BASE_DIR / "data" / "processed" / "scaled_data.joblib"

# Fichier contenant les montants originaux
VALIDATION_PATH = (
    BASE_DIR / "data" / "processed" / "validation_data.joblib"
)

# Dossier des modèles sauvegardés
MODELS_DIR = BASE_DIR / "saved_models"

# Dossier des résultats
OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------
# 2. CHARGEMENT DES DONNEES
# ------------------------------------------------------------

print("=" * 65)
print("CHARGEMENT DES DONNEES")
print("=" * 65)

# Charger les données standardisées
data = joblib.load(DATA_PATH)

X_train = data["X_train"]
X_test = data["X_test"]

y_train = np.asarray(data["y_train"])
y_test = np.asarray(data["y_test"])

# Charger les montants originaux des transactions de test
validation_data = joblib.load(VALIDATION_PATH)

amount_test = np.asarray(validation_data["amount_test"])

# Vérifier la cohérence des dimensions
if not (
    len(X_train) == len(y_train)
    and len(X_test) == len(y_test)
    and len(y_test) == len(amount_test)
):
    raise ValueError("Dimensions des données incohérentes.")

# Vérifier que les labels de Test correspondent
# aux labels enregistrés dans le fichier de validation
if not np.array_equal(
    y_test,
    np.asarray(validation_data["y_test"])
):
    raise ValueError("Les labels de Test ne correspondent pas.")

print("Train :", X_train.shape)
print("Test  :", X_test.shape)

print("Fraudes dans Test :", int(np.sum(y_test == 1)))
print("Transactions légitimes :", int(np.sum(y_test == 0)))


# ------------------------------------------------------------
# 3. ENTRAINEMENT DU MODELE FINAL
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("ENTRAINEMENT DU MODELE FINAL")
print("=" * 65)

# Recréer le modèle avec les mêmes paramètres
# que le Random Forest utilisé lors de la comparaison
final_model = RandomForestClassifier(
    n_estimators=100,
    max_depth=15,
    n_jobs=-1,
    random_state=42
)

# Entraîner le modèle sur l'ensemble du jeu Train
final_model.fit(X_train, y_train)

print("Entraînement terminé.")


# ------------------------------------------------------------
# 4. PREDICTION SUR LE JEU DE TEST
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("PREDICTION SUR LE JEU DE TEST")
print("=" * 65)

# Calculer les probabilités de fraude
y_probabilities = final_model.predict_proba(X_test)[:, 1]

# Classification classique avec un seuil de 0.50
y_pred = (y_probabilities >= 0.50).astype(int)

print("Prédictions terminées.")


# ------------------------------------------------------------
# 5. CALCUL DES METRIQUES DE CLASSIFICATION
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("METRIQUES DE CLASSIFICATION")
print("=" * 65)

# Calculer les métriques classiques
precision = precision_score(
    y_test, y_pred, zero_division=0
)

recall = recall_score(
    y_test, y_pred, zero_division=0
)

f1 = f1_score(
    y_test, y_pred, zero_division=0
)

roc_auc = roc_auc_score(
    y_test, y_probabilities
)

pr_auc = average_precision_score(
    y_test, y_probabilities
)

print(f"Precision : {precision:.4f}")
print(f"Recall    : {recall:.4f}")
print(f"F1-Score  : {f1:.4f}")
print(f"ROC-AUC   : {roc_auc:.4f}")
print(f"PR-AUC    : {pr_auc:.4f}")

# Afficher la matrice de confusion
print("\nMatrice de confusion :")

matrix = confusion_matrix(y_test, y_pred)

print(matrix)

# Afficher le rapport de classification
print("\nRapport de classification :")

print(
    classification_report(
        y_test,
        y_pred,
        target_names=["Legitime", "Fraude"],
        zero_division=0
    )
)


# ------------------------------------------------------------
# 6. APPLICATION DES SEUILS OPTIMAUX
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("APPLICATION DES SEUILS OPTIMAUX")
print("=" * 65)

# Utiliser les seuils trouvés sur Validation
threshold_review = 0.29
threshold_refuse = 0.69

# Utiliser les mêmes paramètres économiques
# que lors de l'optimisation sur Validation
review_fee = 10
false_refusal_rate = 0.20

# Construire les décisions finales
decisions = np.full(
    len(y_probabilities),
    "Accept",
    dtype=object
)

# Transactions envoyées en vérification
reviewed = (
    (y_probabilities >= threshold_review)
    & (y_probabilities < threshold_refuse)
)

# Transactions refusées
refused = y_probabilities >= threshold_refuse

decisions[reviewed] = "Review"
decisions[refused] = "Refuse"

print(f"Seuil de vérification : {threshold_review:.2f}")
print(f"Seuil de refus        : {threshold_refuse:.2f}")


# ------------------------------------------------------------
# 7. ANALYSE DES DECISIONS
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("ANALYSE DES DECISIONS SUR TEST")
print("=" * 65)

# Construire un tableau croisé entre les vraies classes
# et les décisions prises par le système
decision_table = pd.crosstab(
    pd.Series(y_test, name="Classe réelle"),
    pd.Series(decisions, name="Décision"),
    margins=True
)

print(decision_table)

# Calculer le nombre de fraudes selon chaque décision
fraudes_acceptees = np.sum(
    (y_test == 1) & (decisions == "Accept")
)

fraudes_en_review = np.sum(
    (y_test == 1) & (decisions == "Review")
)

fraudes_refusees = np.sum(
    (y_test == 1) & (decisions == "Refuse")
)

# Calculer le nombre de faux refus
faux_refus = np.sum(
    (y_test == 0) & (decisions == "Refuse")
)

print("\nDétail des fraudes :")
print("Fraudes acceptées :", fraudes_acceptees)
print("Fraudes en review :", fraudes_en_review)
print("Fraudes refusées  :", fraudes_refusees)
print("Faux refus        :", faux_refus)

# Calculer le taux de fraudes non acceptées
fraudes_non_acceptees = (
    fraudes_en_review + fraudes_refusees
)

fraud_detection_rate = (
    fraudes_non_acceptees / np.sum(y_test == 1)
)

print(
    f"\nTaux de fraudes non acceptées : "
    f"{fraud_detection_rate * 100:.2f}%"
)


# ------------------------------------------------------------
# 8. CALCUL DU COUT ECONOMIQUE FINAL
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("CALCUL DU COUT ECONOMIQUE FINAL")
print("=" * 65)

# Coût des fraudes acceptées
cost_accepted_fraud = np.sum(
    amount_test[
        (y_test == 1) & (decisions == "Accept")
    ]
)

# Coût des vérifications manuelles
cost_review = (
    np.sum(decisions == "Review") * review_fee
)

# Coût des transactions légitimes refusées
cost_false_refusal = (
    np.sum(
        amount_test[
            (y_test == 0) & (decisions == "Refuse")
        ]
    ) * false_refusal_rate
)

# Coût économique total
total_cost = (
    cost_accepted_fraud
    + cost_review
    + cost_false_refusal
)

print(f"Coût des fraudes acceptées : {cost_accepted_fraud:.2f}")
print(f"Coût des vérifications    : {cost_review:.2f}")
print(f"Coût des faux refus       : {cost_false_refusal:.2f}")
print(f"Coût économique total     : {total_cost:.2f}")


# ------------------------------------------------------------
# 9. SAUVEGARDE DU MODELE FINAL
# ------------------------------------------------------------

# Enregistrer le modèle final entraîné
final_model_path = MODELS_DIR / "random_forest_final.joblib"

joblib.dump(final_model, final_model_path)

print("\nModèle final sauvegardé :", final_model_path)


# ------------------------------------------------------------
# 10. SAUVEGARDE DES RESULTATS
# ------------------------------------------------------------

# Créer un tableau récapitulatif des résultats
results = pd.DataFrame([{
    "Modele": "Random Forest Sans SMOTE",
    "Precision": precision,
    "Recall": recall,
    "F1_Score": f1,
    "ROC_AUC": roc_auc,
    "PR_AUC": pr_auc,
    "Threshold_Review": threshold_review,
    "Threshold_Refuse": threshold_refuse,
    "Fraudes_Acceptees": fraudes_acceptees,
    "Fraudes_Review": fraudes_en_review,
    "Fraudes_Refusees": fraudes_refusees,
    "Faux_Refus": faux_refus,
    "Fraud_Detection_Rate": fraud_detection_rate,
    "Total_Cost": total_cost
}])

# Enregistrer les résultats dans un fichier CSV
results_path = OUTPUT_DIR / "final_evaluation.csv"

results.to_csv(results_path, index=False)

print("\nRésultats sauvegardés :", results_path)

print("\nEvaluation finale terminée avec succès.")
