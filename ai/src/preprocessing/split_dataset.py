"""
Fichier : split_dataset.py

Rôle :
Ce fichier permet de séparer le dataset en ensembles
d'entraînement (Training) et de test (Testing).

Objectifs :
- Construire une séparation des données.
- Préserver autant que possible la distribution des classes.
- Limiter les risques de Data Leakage liés aux groupes de doublons.
- Préparer les données pour l'entraînement et l'évaluation.

Méthode principale :
StratifiedGroupKFold.

Bibliothèques principales :
- Scikit-learn : séparation des données.
- Pandas et NumPy : manipulation des données.

Cette séparation permet d'entraîner le modèle sur certaines
transactions et de tester ses performances sur des données
qu'il n'a pas utilisées pendant l'entraînement.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold


# ==========================================================
# 1. Définition des chemins du projet
# ==========================================================

# Récupération du dossier principal du projet
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Chemin du Dataset nettoyé
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "creditcard_clean.csv"

# Chemin du fichier contenant les indices Train/Test
SPLIT_PATH = PROJECT_ROOT / "data" / "processed" / "train_test_indices.npz"


# ==========================================================
# 2. Chargement du Dataset
# ==========================================================

# Lecture du Dataset préparé
df = pd.read_csv(DATA_PATH)

print("Dimensions du Dataset :", df.shape)


# ==========================================================
# 3. Séparation des Features et de la Target
# ==========================================================

# Les Features représentent les informations des transactions.
X = df.drop(columns=["Class"])

# La Target représente la classe à prédire :
# 0 = Transaction légitime
# 1 = Transaction frauduleuse
y = df["Class"]


# ==========================================================
# 4. Création des groupes de transactions identiques
# ==========================================================

# Chaque groupe rassemble les transactions ayant exactement
# les mêmes valeurs pour toutes les Features.
#
# Cela permet d'empêcher qu'un même groupe de transactions
# soit réparti entre Train et Test.

groups = df.groupby(
    list(X.columns),
    sort=False
).ngroup()

print("\nNombre de groupes uniques :", groups.nunique())


# ==========================================================
# 5. Vérification de la distribution initiale des classes
# ==========================================================

print("\nDistribution initiale des classes :")

print(y.value_counts())

print("\nPourcentage des classes :")

print((y.value_counts(normalize=True) * 100).round(4))


# ==========================================================
# 6. Application du StratifiedGroupKFold
# ==========================================================

# n_splits=5 permet de construire 5 partitions.
# Chaque partition représente approximativement 20 % des données.
#
# shuffle=True mélange les groupes avant la répartition.
# random_state=42 garantit la reproductibilité des résultats.

splitter = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

# Récupération de la première partition :
# 80 % pour Train et 20 % pour Test.
train_indices, test_indices = next(
    splitter.split(X, y, groups=groups)
)


# ==========================================================
# 7. Vérification de la séparation
# ==========================================================

# Extraction des groupes présents dans Train et Test.
train_groups = set(groups.iloc[train_indices])

test_groups = set(groups.iloc[test_indices])

# Vérification qu'aucun groupe ne se trouve dans les deux ensembles.
common_groups = train_groups.intersection(test_groups)

print("\nNombre de transactions Train :", len(train_indices))
print("Nombre de transactions Test :", len(test_indices))

print("\nNombre de groupes communs entre Train et Test :", len(common_groups))


# ==========================================================
# 8. Vérification de la distribution des classes
# ==========================================================

print("\nDistribution des classes dans Train :")

print(y.iloc[train_indices].value_counts())

print("\nDistribution des classes dans Test :")

print(y.iloc[test_indices].value_counts())


# Calcul des pourcentages de fraude dans chaque ensemble.
train_fraud_rate = y.iloc[train_indices].mean() * 100

test_fraud_rate = y.iloc[test_indices].mean() * 100

print("\nTaux de fraude dans Train :", round(train_fraud_rate, 4), "%")

print("Taux de fraude dans Test :", round(test_fraud_rate, 4), "%")


# ==========================================================
# 9. Vérification finale
# ==========================================================

# Une séparation correcte ne doit contenir aucun groupe commun.
if len(common_groups) > 0:
    raise ValueError(
        "Erreur : des groupes identiques sont présents dans Train et Test."
    )

# Vérification que les deux classes sont présentes.
if set(y.iloc[train_indices].unique()) != {0, 1}:
    raise ValueError("Les deux classes ne sont pas présentes dans Train.")

if set(y.iloc[test_indices].unique()) != {0, 1}:
    raise ValueError("Les deux classes ne sont pas présentes dans Test.")


# ==========================================================
# 10. Sauvegarde des indices
# ==========================================================

# Création du dossier de destination si nécessaire.
SPLIT_PATH.parent.mkdir(parents=True, exist_ok=True)

# Sauvegarde des indices pour pouvoir réutiliser
# exactement la même séparation dans les expériences futures.
np.savez(
    SPLIT_PATH,
    train_indices=train_indices,
    test_indices=test_indices
)

print("\nIndices sauvegardés :", SPLIT_PATH)

print("\nTrain/Test Split terminé avec succès !")