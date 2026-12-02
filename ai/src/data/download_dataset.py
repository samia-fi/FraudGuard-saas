"""
Fichier : download_dataset.py

Rôle :
Ce fichier permet de télécharger le dataset Credit Card Fraud Detection
depuis la plateforme OpenML en utilisant son identifiant (ID 1597).

Objectifs :
- Récupérer les données nécessaires au projet FraudGuard.
- Charger le dataset pour pouvoir le manipuler.
- Sauvegarder les données dans un fichier exploitable pour les
  étapes suivantes du projet.

Bibliothèques principales :
- OpenML : téléchargement du dataset.
- Pandas : manipulation et sauvegarde des données.
- Pathlib : gestion des chemins des fichiers.

Cette étape constitue le point de départ du pipeline d'intelligence
artificielle.
"""
# ============================================================
# FRAUDGUARD - DATASET DOWNLOAD
# Dataset: Credit Card Fraud Detection
# OpenML ID: 1597
# ============================================================

import openml
import pandas as pd
from pathlib import Path


# ------------------------------------------------------------
# 1. Définition des chemins du projet
# ------------------------------------------------------------

# Récupérer le dossier racine du projet automatiquement.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Définir le dossier qui contiendra les données originales.
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

# Créer le dossier s'il n'existe pas encore.
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------
# 2. Récupération des informations du dataset OpenML
# ------------------------------------------------------------

# Identifiant officiel du dataset demandé par le professeur.
DATASET_ID = 1597

print("Récupération des informations du dataset...")

# Télécharger les métadonnées du dataset depuis OpenML.
dataset = openml.datasets.get_dataset(DATASET_ID)


# ------------------------------------------------------------
# 3. Vérification des informations et de la licence
# ------------------------------------------------------------

print("\n========== DATASET INFORMATION ==========")

print("Nom :", dataset.name)
print("ID :", dataset.dataset_id)
print("Version :", dataset.version)
# Afficher la licence associée à la copie du dataset téléchargée.
print("Licence :", dataset.licence)
print("Variable cible :", dataset.default_target_attribute)


# ------------------------------------------------------------
# 4. Téléchargement des données
# ------------------------------------------------------------

print("\nTéléchargement des transactions...")

# Récupérer les caractéristiques X et la cible y.
X, y, categorical_indicator, attribute_names = dataset.get_data(
    dataset_format="dataframe",
    target=dataset.default_target_attribute
)


# ------------------------------------------------------------
# 5. Construction du DataFrame complet
# ------------------------------------------------------------

# Regrouper les variables explicatives et la classe cible.
data = X.copy()

# Ajouter la colonne cible indiquant si la transaction
# est légitime (0) ou frauduleuse (1).
data["Class"] = y


# ------------------------------------------------------------
# 6. Sauvegarde du dataset original
# ------------------------------------------------------------

# Définir le chemin du fichier CSV.
output_file = RAW_DATA_DIR / "creditcard.csv"

# Sauvegarder les données sans ajouter d'index.
data.to_csv(output_file, index=False)


# ------------------------------------------------------------
# 7. Vérification du téléchargement
# ------------------------------------------------------------

print("\n========== DOWNLOAD RESULTS ==========")

print("Dimensions :", data.shape)

print("\nAperçu des données :")
print(data.head())

print("\nRépartition des classes :")
print(data["Class"].value_counts())

print("\nPourcentage des classes :")
print(data["Class"].value_counts(normalize=True) * 100)

print("\nColonnes disponibles :")
print(data.columns.tolist())

print("\nFichier sauvegardé :", output_file)

print("\nTéléchargement terminé avec succès !")