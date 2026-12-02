"""
Fichier : prepare_validation.py

Rôle :
Ce fichier prépare les données de validation utilisées pendant
le développement et le réglage du modèle.

Objectifs :
- Préparer un ensemble de validation.
- Respecter la séparation des groupes de données.
- Appliquer les transformations nécessaires.
- Préparer les données pour les expériences de validation.

Bibliothèques principales :
- Scikit-learn : séparation et standardisation.
- Imbalanced-learn : gestion du déséquilibre si nécessaire.
- Joblib : sauvegarde et chargement des objets.

La validation permet de comparer et d'ajuster les modèles
avant l'évaluation finale sur les données de test.
"""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler
from imblearn.over_sampling import SMOTE


# ============================================================
# 1. Définir les chemins du projet
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "data" / "processed" / "creditcard_clean.csv"

INDICES_PATH = PROJECT_ROOT / "data" / "processed" / "train_test_indices.npz"

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

SCALER_PATH = PROJECT_ROOT / "saved_models" / "validation_scaler.joblib"

OUTPUT_PATH = OUTPUT_DIR / "validation_data.joblib"


# ============================================================
# 2. Charger le Dataset et les indices du premier Split
# ============================================================

print("=" * 65)
print("PREPARATION DES DONNEES DE VALIDATION")
print("=" * 65)

print("\nChargement du Dataset...")

df = pd.read_csv(DATA_PATH)

# Charger les indices du Train et du Test original
indices = np.load(INDICES_PATH)

train_indices = indices["train_indices"]
test_indices = indices["test_indices"]

# Séparer les Features et la variable cible
X = df.drop(columns=["Class"])
y = df["Class"]

# Récupérer uniquement les données du Train original
X_train = X.iloc[train_indices].copy()
y_train = y.iloc[train_indices].copy()

# Conserver les données du Test pour l'évaluation finale
X_test = X.iloc[test_indices].copy()
y_test = y.iloc[test_indices].copy()

# IMPORTANT :
# Récupérer les montants originaux avant toute standardisation.
# Ils seront nécessaires pour calculer les coûts financiers
# lors de l'optimisation des seuils de décision.

amount_test = df.iloc[test_indices]["Amount"].copy()

print("\nDimensions du Train original :", X_train.shape)
print("Dimensions du Test final :", X_test.shape)


# ============================================================
# 3. Identifier les groupes de transactions identiques
# ============================================================

# Les transactions ayant les mêmes Features appartiennent
# au même groupe afin d'éviter le Data Leakage.

groups = X_train.groupby(
    list(X_train.columns),
    sort=False
).ngroup()

print("\nNombre de groupes dans Train :", groups.nunique())


# ============================================================
# 4. Diviser Train en Train interne et Validation
# ============================================================

# StratifiedGroupKFold permet de :
# - conserver approximativement la distribution des classes ;
# - garder les groupes de transactions identiques ensemble.

splitter = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

train_sub_indices, validation_indices = next(
    splitter.split(X_train, y_train, groups=groups)
)

# Construire les deux ensembles
X_train_sub = X_train.iloc[train_sub_indices].copy()
y_train_sub = y_train.iloc[train_sub_indices].copy()

X_validation = X_train.iloc[validation_indices].copy()
y_validation = y_train.iloc[validation_indices].copy()

# Récupérer les montants originaux de Validation.
# On utilise les indices du DataFrame original pour garder
# la correspondance exacte entre les transactions et leurs montants.

amount_validation = df.loc[X_validation.index, "Amount"].copy()

print("\nDimensions du Train interne :", X_train_sub.shape)
print("Dimensions de Validation :", X_validation.shape)


# ============================================================
# 5. Vérifier l'absence de groupes communs
# ============================================================

groups_train = set(groups.iloc[train_sub_indices])
groups_validation = set(groups.iloc[validation_indices])

common_groups = groups_train.intersection(groups_validation)

print("\nGroupes communs :", len(common_groups))

if common_groups:
    raise ValueError(
        "Data Leakage détecté entre Train et Validation."
    )


# ============================================================
# 6. Appliquer le Feature Scaling
# ============================================================

# Créer le StandardScaler
scaler = StandardScaler()

# Apprendre les paramètres uniquement sur Train interne
X_train_scaled = scaler.fit_transform(X_train_sub)

# Appliquer les mêmes paramètres sur Validation
X_validation_scaled = scaler.transform(X_validation)

# Convertir les résultats en DataFrames
X_train_scaled = pd.DataFrame(
    X_train_scaled,
    columns=X.columns,
    index=X_train_sub.index
)

X_validation_scaled = pd.DataFrame(
    X_validation_scaled,
    columns=X.columns,
    index=X_validation.index
)


# ============================================================
# 7. Appliquer SMOTE uniquement sur Train interne
# ============================================================

# SMOTE génère des exemples synthétiques de la classe minoritaire.
# Il est appliqué uniquement sur Train pour éviter le Data Leakage.

smote = SMOTE(
    random_state=42,
    k_neighbors=5
)

X_train_smote, y_train_smote = smote.fit_resample(
    X_train_scaled,
    y_train_sub
)

print("\nDistribution avant SMOTE :")
print(y_train_sub.value_counts().sort_index())

print("\nDistribution après SMOTE :")
print(y_train_smote.value_counts().sort_index())


# ============================================================
# 8. Vérifier les distributions des ensembles
# ============================================================

print("\nDistribution de Validation :")
print(y_validation.value_counts().sort_index())

print("\nDistribution du Test final :")
print(y_test.value_counts().sort_index())


# ============================================================
# 9. Vérifier les montants originaux
# ============================================================

# Vérifier que chaque transaction possède un montant.
# Les montants doivent rester dans leur unité originale.

if amount_validation.isna().any():
    raise ValueError("Montants manquants dans Validation.")

if amount_test.isna().any():
    raise ValueError("Montants manquants dans Test.")

print("\nDimensions des montants originaux :")
print("Amount Validation :", amount_validation.shape)
print("Amount Test       :", amount_test.shape)


# ============================================================
# 10. Sauvegarder les données préparées
# ============================================================

# Sauvegarder :
# - Train sans SMOTE ;
# - Train avec SMOTE ;
# - Validation sans SMOTE ;
# - Test original sans SMOTE ;
# - Montants originaux de Validation et Test.

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
SCALER_PATH.parent.mkdir(parents=True, exist_ok=True)

validation_data = {
    "X_train_original": X_train_scaled,
    "y_train_original": y_train_sub,

    "X_train_smote": X_train_smote,
    "y_train_smote": y_train_smote,

    "X_validation": X_validation_scaled,
    "y_validation": y_validation,

    "X_test_original": X_test,
    "y_test": y_test,

    # Montants originaux pour le calcul des coûts financiers
    "amount_validation": amount_validation,
    "amount_test": amount_test
}

joblib.dump(
    validation_data,
    OUTPUT_PATH
)

# Sauvegarder le scaler utilisé pour cette validation
joblib.dump(
    scaler,
    SCALER_PATH
)


# ============================================================
# 11. Afficher le bilan final
# ============================================================

print("\n" + "=" * 65)
print("BILAN FINAL")
print("=" * 65)

print("\nDonnées sauvegardées :")
print("- Train original :", X_train_scaled.shape)
print("- Train avec SMOTE :", X_train_smote.shape)
print("- Validation :", X_validation_scaled.shape)
print("- Test final :", X_test.shape)

print("\nMontants originaux sauvegardés :")
print("- Amount Validation :", len(amount_validation))
print("- Amount Test :", len(amount_test))

print("\nFichiers sauvegardés :")
print("- data/processed/validation_data.joblib")
print("- saved_models/validation_scaler.joblib")

print("\nPréparation de la validation terminée avec succès !")