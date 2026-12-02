"""
Fichier : benchmark_inference.py

Rôle :
Ce fichier mesure les performances temporelles du service
d'inférence.

Objectifs :
- Exécuter plusieurs prédictions.
- Mesurer le temps nécessaire pour chaque inférence.
- Calculer différentes statistiques de latence :
  Mean, P50, P95 et Maximum.
- Vérifier la rapidité du modèle lors du traitement
  de nouvelles transactions.

Bibliothèques principales :
- Time : mesure du temps d'exécution.
- NumPy : calcul des statistiques.
- Pandas : organisation des résultats.

Résultat :
Le benchmark réalisé sur 1000 requêtes a donné un P95
de 34,54 millisecondes.

Cette mesure concerne l'inférence du modèle IA et non
la totalité du système Backend.
"""

import time
import joblib
import numpy as np
import pandas as pd
from pathlib import Path


# ============================================================
# 1. Définition des chemins du projet
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = BASE_DIR / "saved_models" / "random_forest_final.joblib"
SCALER_PATH = BASE_DIR / "saved_models" / "standard_scaler.joblib"
DATA_PATH = BASE_DIR / "data" / "processed" / "validation_data.joblib"


# ============================================================
# 2. Chargement du modèle, du scaler et des données
# ============================================================

print("Chargement des fichiers...")

model = joblib.load(MODEL_PATH)
scaler = joblib.load(SCALER_PATH)
data = joblib.load(DATA_PATH)

# On utilise les données de test originales, avant normalisation.
# Cela permet de mesurer également le temps du StandardScaler.
X_test = data["X_test_original"]

print("Modèle chargé :", type(model).__name__)
print("Scaler chargé :", type(scaler).__name__)
print("Dimensions du Test :", X_test.shape)


# ============================================================
# 3. Définition des seuils optimisés
# ============================================================

# Seuils obtenus précédemment sur le jeu de validation.
THRESHOLD_REVIEW = 0.29
THRESHOLD_REFUSE = 0.69


# ============================================================
# 4. Fonction de prédiction et de décision
# ============================================================

def predict_transaction(transaction):
    """
    Prépare une transaction, calcule sa probabilité de fraude
    et retourne une décision métier.
    """

    # Normalisation de la transaction.
    # On conserve les noms des variables après transformation.
    transaction_scaled = pd.DataFrame(
        scaler.transform(transaction),
        columns=transaction.columns,
        index=transaction.index
    )

    # Calcul de la probabilité de fraude.
    fraud_probability = model.predict_proba(transaction_scaled)[0, 1]

    # Application des deux seuils de décision.
    if fraud_probability < THRESHOLD_REVIEW:
        decision = "ACCEPT"

    elif fraud_probability < THRESHOLD_REFUSE:
        decision = "REVIEW"

    else:
        decision = "REFUSE"

    return fraud_probability, decision


# ============================================================
# 5. Préparation des transactions à tester
# ============================================================

# Sélection aléatoire de 1 000 transactions représentatives.
# random_state=42 garantit la reproductibilité du test.
N_TRANSACTIONS = min(1000, len(X_test))

X_sample = X_test.sample(
    n=N_TRANSACTIONS,
    random_state=42
)

transactions = [
    X_sample.iloc[[i]]
    for i in range(len(X_sample))
]


# ============================================================
# 6. Warm-up : initialisation avant la mesure
# ============================================================

print("\nPréparation du benchmark...")

# Quelques prédictions préliminaires permettent de réduire
# l'influence du premier appel sur les résultats.
for transaction in transactions[:20]:
    predict_transaction(transaction)


# ============================================================
# 7. Mesure du temps d'inférence
# ============================================================

latencies_ms = []
decisions = []

print("\nMesure des performances...")

for transaction in transactions:

    # Début du chronométrage.
    start_time = time.perf_counter_ns()

    # Prétraitement, prédiction et décision.
    probability, decision = predict_transaction(transaction)

    # Fin du chronométrage.
    end_time = time.perf_counter_ns()

    # Conversion des nanosecondes en millisecondes.
    latency_ms = (end_time - start_time) / 1_000_000

    latencies_ms.append(latency_ms)
    decisions.append(decision)


# ============================================================
# 8. Calcul des indicateurs de performance
# ============================================================

latencies_ms = np.array(latencies_ms)

mean_latency = np.mean(latencies_ms)
median_latency = np.percentile(latencies_ms, 50)
p95_latency = np.percentile(latencies_ms, 95)
max_latency = np.max(latencies_ms)

# Pourcentage des transactions traitées en moins de 100 ms.
under_100_ms = np.mean(latencies_ms < 100) * 100


# ============================================================
# 9. Affichage des résultats
# ============================================================

print("\n" + "=" * 55)
print("       BENCHMARK DE PERFORMANCE - FRAUDGUARD IA")
print("=" * 55)

print(f"Nombre de transactions testées : {N_TRANSACTIONS}")
print(f"Latence moyenne                : {mean_latency:.4f} ms")
print(f"Latence médiane (p50)          : {median_latency:.4f} ms")
print(f"Latence p95                    : {p95_latency:.4f} ms")
print(f"Latence maximale               : {max_latency:.4f} ms")

print(f"Transactions sous 100 ms       : {under_100_ms:.2f} %")

print("\nRépartition des décisions :")
for decision, count in pd.Series(decisions).value_counts().items():
    print(f"{decision:10s} : {count}")

print("\n" + "=" * 55)

if p95_latency < 100:
    print("Résultat IA : P95 inférieur à 100 ms.")
else:
    print("Résultat IA : P95 supérieur ou égal à 100 ms.")

print("=" * 55)