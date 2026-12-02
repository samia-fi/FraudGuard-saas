"""
Fichier : verify_original_arff.py

Rôle :
Ce fichier permet de vérifier le fichier original du dataset
Credit Card Fraud Detection au format ARFF.

Objectifs :
- Accéder au fichier original.
- Vérifier sa disponibilité.
- Télécharger le fichier si nécessaire.
- Préparer le fichier pour une éventuelle conversion.

Bibliothèques principales :
- Pathlib : gestion des chemins et des fichiers.
- urllib.request : téléchargement du fichier depuis Internet.

Cette étape permet de contrôler la source originale des données.
"""

from pathlib import Path
import urllib.request

# Récupération du dossier principal du projet
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# URL officielle du fichier ARFF sur OpenML
DATASET_URL = "https://openml.org/data/v1/download/1673544/creditcard.arff"

# Chemin de sauvegarde du fichier original
ARFF_PATH = PROJECT_ROOT / "data" / "raw" / "creditcard_original.arff"

# Création du dossier de destination
ARFF_PATH.parent.mkdir(parents=True, exist_ok=True)


# Fonction affichant la progression du téléchargement
def show_progress(block_count, block_size, total_size):
    downloaded = block_count * block_size

    if total_size > 0:
        percentage = min(downloaded / total_size * 100, 100)

        print(
            f"\rTéléchargement : {percentage:.2f}% "
            f"({downloaded / (1024 * 1024):.2f} MB / "
            f"{total_size / (1024 * 1024):.2f} MB)",
            end=""
        )


print("Téléchargement du fichier ARFF original...")

try:
    # Téléchargement avec affichage de la progression
    urllib.request.urlretrieve(
        DATASET_URL,
        ARFF_PATH,
        reporthook=show_progress
    )

    print("\n\nTéléchargement terminé avec succès !")
    print("Fichier sauvegardé :", ARFF_PATH)

    # Vérification des attributs du fichier ARFF
    print("\nVérification des attributs :")

    with open(ARFF_PATH, "r", encoding="utf-8", errors="replace") as file:
        for line in file:
            if line.strip().lower().startswith("@attribute"):
                print(line.strip())

            # Arrêt après la déclaration des attributs
            if line.strip().lower().startswith("@data"):
                break

except Exception as error:
    print("\nErreur pendant le téléchargement :", error)