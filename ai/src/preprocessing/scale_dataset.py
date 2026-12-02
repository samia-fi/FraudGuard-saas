"""
Fichier : scale_dataset.py

Rôle :
Ce fichier réalise la standardisation des variables numériques
à l'aide de StandardScaler.

Objectifs :
- Ajuster le scaler sur les données d'entraînement.
- Transformer les variables numériques.
- Réutiliser le même scaler pour les autres ensembles de données.
- Sauvegarder le scaler pour une utilisation ultérieure.

Bibliothèque principale :
- Scikit-learn : StandardScaler.

La standardisation permet de rendre les échelles des variables
plus comparables.

Important :
Le scaler est ajusté uniquement sur les données d'entraînement
afin d'éviter le Data Leakage.
"""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.preprocessing import StandardScaler


# ============================================================
# 1. تحديد المسارات
# ============================================================

# Récupérer le dossier principal du projet
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Chemin du Dataset nettoyé
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "creditcard_clean.csv"

# Chemin contenant les indices Train et Test
INDICES_PATH = PROJECT_ROOT / "data" / "processed" / "train_test_indices.npz"

# Dossier de sauvegarde des données préparées
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

# Chemin de sauvegarde du StandardScaler
SCALER_PATH = PROJECT_ROOT / "saved_models" / "standard_scaler.joblib"


# ============================================================
# 2. Charger le Dataset et les indices
# ============================================================

print("Chargement du Dataset nettoyé...")

df = pd.read_csv(DATA_PATH)

print("Dimensions du Dataset :", df.shape)

# Charger les indices sauvegardés pendant le Train/Test Split
indices = np.load(INDICES_PATH)

train_indices = indices["train_indices"]
test_indices = indices["test_indices"]


# ============================================================
# 3. Séparer les Features et la variable cible
# ============================================================

# X contient les variables explicatives
X = df.drop(columns=["Class"])

# y contient la variable cible :
# 0 = Transaction légitime
# 1 = Transaction frauduleuse
y = df["Class"]

# Construire les ensembles Train et Test
X_train = X.iloc[train_indices].copy()
X_test = X.iloc[test_indices].copy()

y_train = y.iloc[train_indices].copy()
y_test = y.iloc[test_indices].copy()

print("\nDimensions de X_train :", X_train.shape)
print("Dimensions de X_test :", X_test.shape)


# ============================================================
# 4. Appliquer le StandardScaler
# ============================================================

# Créer l'objet StandardScaler
scaler = StandardScaler()

# Apprendre les paramètres uniquement sur les données Train
# Cela permet d'éviter le Data Leakage
X_train_scaled = scaler.fit_transform(X_train)

# Appliquer les mêmes paramètres sur les données Test
# On utilise transform() et non fit_transform()
X_test_scaled = scaler.transform(X_test)

# Reconvertir les tableaux NumPy en DataFrames
# pour conserver les noms des Features
X_train_scaled = pd.DataFrame(
    X_train_scaled,
    columns=X.columns,
    index=X_train.index
)

X_test_scaled = pd.DataFrame(
    X_test_scaled,
    columns=X.columns,
    index=X_test.index
)


# ============================================================
# 5. Vérifier les résultats du Scaling
# ============================================================

print("\nMoyennes des Features après Scaling (Train) :")
print(X_train_scaled.mean().round(4))

print("\nÉcarts-types des Features après Scaling (Train) :")
print(X_train_scaled.std().round(4))

print("\nVérification des valeurs manquantes :")
print("Train :", X_train_scaled.isnull().sum().sum())
print("Test :", X_test_scaled.isnull().sum().sum())


# ============================================================
# 6. Sauvegarder les données préparées
# ============================================================

# Sauvegarder les données avec leurs labels
joblib.dump(
    {
        "X_train": X_train_scaled,
        "X_test": X_test_scaled,
        "y_train": y_train,
        "y_test": y_test
    },
    OUTPUT_DIR / "scaled_data.joblib"
)

# Sauvegarder le scaler pour pouvoir le réutiliser
SCALER_PATH.parent.mkdir(parents=True, exist_ok=True)
joblib.dump(scaler, SCALER_PATH)


# ============================================================
# 7. Afficher le bilan final
# ============================================================

print("\nFichiers sauvegardés avec succès :")
print("- data/processed/scaled_data.joblib")
print("- saved_models/standard_scaler.joblib")

print("\nDimensions finales :")
print("X_train_scaled :", X_train_scaled.shape)
print("X_test_scaled :", X_test_scaled.shape)

print("\nFeature Scaling terminé avec succès !")
