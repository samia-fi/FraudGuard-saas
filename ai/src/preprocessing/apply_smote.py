"""
Fichier : apply_smote.py

Rôle :
Ce fichier applique la technique SMOTE pour traiter le déséquilibre
entre les classes Normal et Fraud.

Objectifs :
- Identifier la classe minoritaire.
- Générer des exemples synthétiques de la classe minoritaire.
- Préparer des données d'entraînement équilibrées pour les expériences.

Bibliothèque principale :
- Imbalanced-learn : méthode SMOTE.

SMOTE permet d'améliorer la représentation de la classe Fraud
pendant les expériences d'entraînement.

Important :
SMOTE est appliqué uniquement aux données d'entraînement,
et non aux données de test.
Le modèle final sélectionné dans notre projet est Random Forest
sans SMOTE.
"""

from pathlib import Path

import joblib
import pandas as pd

from imblearn.over_sampling import SMOTE


# ============================================================
# 1. Définir les chemins du projet
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Fichier contenant les données après Scaling
SCALED_DATA_PATH = (
    PROJECT_ROOT / "data" / "processed" / "scaled_data.joblib"
)

# Dossier de sauvegarde
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

# Fichier contenant les données après SMOTE
SMOTE_DATA_PATH = OUTPUT_DIR / "smote_data.joblib"


# ============================================================
# 2. Charger les données préparées
# ============================================================

print("Chargement des données après Scaling...")

data = joblib.load(SCALED_DATA_PATH)

X_train = data["X_train"]
X_test = data["X_test"]

y_train = data["y_train"]
y_test = data["y_test"]

print("\nDimensions initiales :")
print("X_train :", X_train.shape)
print("X_test :", X_test.shape)


# ============================================================
# 3. Afficher la distribution initiale des classes
# ============================================================

print("\nDistribution des classes avant SMOTE :")

print(y_train.value_counts().sort_index())

print("\nPourcentage des classes avant SMOTE :")

print(
    (y_train.value_counts(normalize=True) * 100)
    .sort_index()
    .round(4)
)


# ============================================================
# 4. Appliquer SMOTE uniquement sur Train
# ============================================================

# Fixer random_state pour obtenir des résultats reproductibles
# k_neighbors=5 est la valeur standard de SMOTE
smote = SMOTE(
    random_state=42,
    k_neighbors=5
)

# Générer des exemples synthétiques pour la classe minoritaire
# Le Test n'est jamais utilisé dans cette opération
X_train_smote, y_train_smote = smote.fit_resample(
    X_train,
    y_train
)


# ============================================================
# 5. Afficher la distribution après SMOTE
# ============================================================

print("\nDistribution des classes après SMOTE :")

print(y_train_smote.value_counts().sort_index())

print("\nPourcentage des classes après SMOTE :")

print(
    (y_train_smote.value_counts(normalize=True) * 100)
    .sort_index()
    .round(4)
)


# ============================================================
# 6. Vérifier les dimensions après SMOTE
# ============================================================

print("\nDimensions après SMOTE :")

print("X_train_smote :", X_train_smote.shape)
print("y_train_smote :", y_train_smote.shape)

# Vérifier que les deux classes sont équilibrées
class_counts = y_train_smote.value_counts()

if class_counts.nunique() != 1:
    raise ValueError("Les classes ne sont pas équilibrées après SMOTE.")


# ============================================================
# 7. Sauvegarder les données
# ============================================================

# Sauvegarder Train après SMOTE et Test original sans modification
joblib.dump(
    {
        "X_train_smote": X_train_smote,
        "y_train_smote": y_train_smote,
        "X_train_original": X_train,
        "y_train_original": y_train,
        "X_test": X_test,
        "y_test": y_test
    },
    SMOTE_DATA_PATH
)


# ============================================================
# 8. Afficher le bilan final
# ============================================================

print("\nFichier sauvegardé :")
print("data/processed/smote_data.joblib")

print("\nVérification du Test :")
print("Nombre de transactions Test :", len(X_test))
print("Distribution Test :")
print(y_test.value_counts().sort_index())

print("\nSMOTE terminé avec succès !")
