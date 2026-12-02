from pathlib import Path
import pandas as pd
from scipy.io import arff

# Récupération du dossier principal du projet
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Chemin du fichier ARFF original
ARFF_PATH = PROJECT_ROOT / "data" / "raw" / "creditcard_original.arff"

# Chemin du nouveau fichier CSV
CSV_PATH = PROJECT_ROOT / "data" / "raw" / "creditcard.csv"

print("Chargement du fichier ARFF original...")

# Lecture des données ARFF
data, metadata = arff.loadarff(ARFF_PATH)

# Conversion en DataFrame Pandas
df = pd.DataFrame(data)

# Conversion de Class de bytes vers des entiers
df["Class"] = df["Class"].astype(int)

print("Dimensions du Dataset :", df.shape)

# Vérification de la présence de toutes les colonnes
print("\nColonnes disponibles :")
print(df.columns.tolist())

# Vérification de la distribution des classes
print("\nDistribution des classes :")
print(df["Class"].value_counts())

# Sauvegarde au format CSV
df.to_csv(CSV_PATH, index=False)

print("\nConversion terminée avec succès !")
print("Fichier sauvegardé :", CSV_PATH)