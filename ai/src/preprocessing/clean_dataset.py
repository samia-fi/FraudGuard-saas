"""
Fichier : clean_dataset.py

Rôle :
Ce fichier est consacré au nettoyage et à la validation des données.

Objectifs :
- Vérifier la présence de valeurs manquantes.
- Identifier les valeurs infinies ou non valides.
- Nettoyer les données selon les règles définies dans le projet.
- Préparer un dataset cohérent pour les étapes suivantes.

Bibliothèques principales :
- Pandas : manipulation des données.
- NumPy : opérations numériques et vérification des valeurs.

Le nettoyage est une étape essentielle pour éviter que les
problèmes de qualité des données affectent l'apprentissage
du modèle.
"""

from pathlib import Path
import pandas as pd

# Récupération du dossier principal du projet
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Chemin du Dataset original au format CSV
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "creditcard.csv"

# Chemin du Dataset préparé
PROCESSED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "creditcard_clean.csv"


# 1. Chargement du Dataset
print("Chargement du Dataset original...")

df = pd.read_csv(RAW_DATA_PATH)

print("Dimensions originales :", df.shape)


# 2. Vérification des colonnes attendues
expected_features = ["Time"] + [
    f"V{i}" for i in range(1, 29)
] + ["Amount"]

expected_columns = expected_features + ["Class"]

missing_columns = [
    col for col in expected_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Colonnes manquantes : {missing_columns}"
    )

# Réorganisation des colonnes selon la structure attendue
df = df[expected_columns]

print("\nNombre de Features :", len(expected_features))
print("Présence de Time :", "Time" in df.columns)


# 3. Vérification des valeurs manquantes
missing_values = df.isnull().sum().sum()

print("\nNombre total de valeurs manquantes :", missing_values)


# 4. Vérification des valeurs infinies
infinite_values = (
    df.select_dtypes(include="number")
    .isin([float("inf"), float("-inf")])
    .sum()
    .sum()
)

print("Nombre total de valeurs infinies :", infinite_values)


# 5. Vérification de la variable cible
classes = set(df["Class"].unique())

print("\nClasses présentes :", classes)

if classes != {0, 1}:
    raise ValueError("Les classes attendues sont 0 et 1.")


# 6. Vérification des doublons
duplicates_count = df.duplicated().sum()

print("\nNombre de doublons détectés :", duplicates_count)

# Les doublons sont conservés pour le moment.
# Leur traitement sera décidé avant la séparation Train/Test.


# 7. Vérification des colonnes non numériques
non_numeric_columns = df.select_dtypes(
    exclude="number"
).columns.tolist()

print("\nColonnes non numériques :", non_numeric_columns)


# 8. Validation finale
if missing_values > 0:
    raise ValueError("Le Dataset contient des valeurs manquantes.")

if infinite_values > 0:
    raise ValueError("Le Dataset contient des valeurs infinies.")

if non_numeric_columns:
    raise ValueError("Certaines colonnes ne sont pas numériques.")


# 9. Sauvegarde du Dataset préparé
PROCESSED_DATA_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(PROCESSED_DATA_PATH, index=False)

print("\nDataset préparé sauvegardé :", PROCESSED_DATA_PATH)
print("Dimensions finales :", df.shape)

print("\nData Cleaning terminé avec succès !")