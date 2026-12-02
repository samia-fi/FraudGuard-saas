"""
Fichier : explore_dataset.py

Rôle :
Ce fichier réalise une première exploration du dataset
Credit Card Fraud Detection.

Objectifs :
- Examiner la structure générale du dataset.
- Identifier le nombre de lignes et de colonnes.
- Observer les variables disponibles.
- Étudier la distribution des classes Normal et Fraud.

Bibliothèques principales :
- Pandas : analyse et manipulation des données.
- NumPy : opérations numériques.

Cette étape permet de comprendre les données avant de commencer
leur nettoyage et leur préparation.
"""

# ============================================================
# FRAUDGUARD - EXPLORATORY DATA ANALYSIS (EDA)
# Analyse exploratoire du dataset Credit Card Fraud Detection
# OpenML Dataset ID: 1597
# ============================================================

import pandas as pd
from pathlib import Path


# ------------------------------------------------------------
# 1. Définition du chemin du dataset
# ------------------------------------------------------------

# Récupérer automatiquement le dossier racine du projet.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Définir le chemin du fichier CSV téléchargé.
DATASET_PATH = PROJECT_ROOT / "data" / "raw" / "creditcard.csv"


# ------------------------------------------------------------
# 2. Chargement des données
# ------------------------------------------------------------

# Charger le dataset dans un DataFrame Pandas.
df = pd.read_csv(DATASET_PATH)

print("=" * 60)
print("1. INFORMATIONS GENERALES")
print("=" * 60)

# Afficher le nombre de lignes et de colonnes.
print("Dimensions du dataset :", df.shape)

# Afficher les noms des variables.
print("\nColonnes disponibles :")
print(df.columns.tolist())


# ------------------------------------------------------------
# 3. Informations sur les variables
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("2. TYPES DES VARIABLES")
print("=" * 60)

# Afficher les types de données et les valeurs non nulles.
df.info()


# ------------------------------------------------------------
# 4. Analyse statistique descriptive
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("3. STATISTIQUES DESCRIPTIVES")
print("=" * 60)

# Calculer les principales statistiques descriptives.
print(df.describe().T)


# ------------------------------------------------------------
# 5. Vérification des valeurs manquantes
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("4. VALEURS MANQUANTES")
print("=" * 60)

# Compter les valeurs manquantes dans chaque colonne.
missing_values = df.isnull().sum()

print(missing_values)

# Calculer le nombre total de valeurs manquantes.
print("\nTotal des valeurs manquantes :", missing_values.sum())


# ------------------------------------------------------------
# 6. Analyse des classes
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("5. DISTRIBUTION DES CLASSES")
print("=" * 60)

# Compter les transactions légitimes et frauduleuses.
class_counts = df["Class"].value_counts()

print(class_counts)

# Calculer les pourcentages de chaque classe.
class_percentages = df["Class"].value_counts(normalize=True) * 100

print("\nPourcentages :")
print(class_percentages)

# Calculer le ratio entre les transactions légitimes et frauduleuses.
print(
    "\nRatio Legitimate / Fraud :",
    round(class_counts[0] / class_counts[1], 2)
)


# ------------------------------------------------------------
# 7. Analyse des transactions dupliquées
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("6. TRANSACTIONS DUPLIQUEES")
print("=" * 60)

# Identifier les lignes dupliquées dans le dataset.
duplicates = df.duplicated().sum()

print("Nombre de lignes dupliquées :", duplicates)

# Afficher le nombre de doublons par classe.
print("\nDoublons par classe :")
print(df[df.duplicated()]["Class"].value_counts())


# ------------------------------------------------------------
# 8. Analyse du montant des transactions
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("7. ANALYSE DE LA VARIABLE AMOUNT")
print("=" * 60)

# Calculer les statistiques du montant des transactions.
print(df["Amount"].describe())

# Comparer les montants selon la classe.
print("\nMontant moyen par classe :")
print(df.groupby("Class")["Amount"].mean())

print("\nMontant médian par classe :")
print(df.groupby("Class")["Amount"].median())


# ------------------------------------------------------------
# 9. Vérification des valeurs de la cible
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("8. VERIFICATION DE LA VARIABLE CIBLE")
print("=" * 60)

# Vérifier que la cible contient uniquement 0 et 1.
print("Classes présentes :", sorted(df["Class"].unique()))

print("\nAnalyse exploratoire terminée avec succès !")