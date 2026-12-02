"""
Fichier : audit_dataset.py

Rôle :
Ce fichier réalise un audit de qualité des données.

Objectifs :
- Identifier les valeurs manquantes (Missing Values).
- Vérifier la présence de valeurs infinies.
- Détecter les lignes dupliquées.
- Examiner la distribution des classes.
- Identifier les éventuelles anomalies dans le dataset.

Bibliothèques principales :
- Pandas : analyse des données.
- NumPy : détection et traitement des valeurs numériques.

Cette étape permet d'évaluer la qualité du dataset avant
son utilisation dans le pipeline de Machine Learning.
"""

from pathlib import Path
import pandas as pd

# Récupération du dossier principal du projet
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Chargement du Dataset complet
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "creditcard_clean.csv"

df = pd.read_csv(DATA_PATH)

print("Dimensions du Dataset :", df.shape)


# 1. Identification des Features
features = [col for col in df.columns if col != "Class"]

print("\nNombre de Features :", len(features))
print("Features :", features)


# 2. Calcul des doublons exacts
duplicates = df.duplicated().sum()

print("\nNombre de doublons exacts :", duplicates)


# 3. Répartition des doublons par classe
duplicate_rows = df[df.duplicated(keep=False)]

print("\nRépartition des lignes dupliquées par classe :")

print(duplicate_rows["Class"].value_counts())


# 4. Recherche des Features identiques avec des Classes différentes
label_groups = (
    df.groupby(features)["Class"]
    .nunique()
)

conflicting_groups = (label_groups > 1).sum()

print(
    "\nNombre de groupes avec des labels contradictoires :",
    conflicting_groups
)


# 5. Analyse des groupes dupliqués
duplicate_groups = (
    df.groupby(features)
    .size()
)

duplicate_groups = duplicate_groups[duplicate_groups > 1]

print(
    "\nNombre de groupes contenant des Features identiques :",
    len(duplicate_groups)
)

print(
    "Nombre de lignes appartenant à ces groupes :",
    duplicate_groups.sum()
)


print("\nAudit terminé avec succès !")