"""
Fichier : optimize_thresholds.py

Rôle :
Ce fichier permet d'optimiser les seuils de décision utilisés
par le modèle de détection de fraude.

Objectifs :
- Étudier les probabilités prédites par le modèle.
- Tester différentes valeurs de seuils.
- Évaluer les décisions selon les hypothèses de coût définies.
- Sélectionner les seuils adaptés à notre système de décision.

Seuils retenus :
- REVIEW : 0.29.
- REFUSE : 0.69.

Trois décisions sont possibles :
- ACCEPT : probabilité inférieure à 0.29.
- REVIEW : probabilité comprise entre 0.29 et 0.69.
- REFUSE : probabilité supérieure ou égale à 0.69.

Cette étape permet de transformer la probabilité produite
par le modèle en une décision exploitable par FraudGuard.

Les coûts utilisés dans l'optimisation sont des hypothèses
expérimentales définies pour notre projet.
"""

# ============================================================
# FRAUDGUARD - OPTIMISATION DES DEUX SEUILS DE DECISION
# ============================================================

import joblib
import numpy as np
import pandas as pd
from pathlib import Path


# ------------------------------------------------------------
# 1. DEFINITION DES CHEMINS DU PROJET
# ------------------------------------------------------------

# Déterminer le chemin racine du projet
BASE_DIR = Path(__file__).resolve().parents[2]

# Chemin du fichier contenant les données de validation
DATA_PATH = (
    BASE_DIR / "data" / "processed" / "validation_data.joblib"
)

# Chemin du modèle Random Forest
MODEL_PATH = (
    BASE_DIR / "saved_models" / "random_forest_original.joblib"
)

# Dossier de sauvegarde des résultats
OUTPUT_DIR = BASE_DIR / "data" / "processed"

# Créer le dossier de sortie s'il n'existe pas
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------
# 2. CHARGEMENT DES DONNEES
# ------------------------------------------------------------

print("=" * 65)
print("CHARGEMENT DES DONNEES")
print("=" * 65)

# Charger les données préparées
data = joblib.load(DATA_PATH)

# Récupérer les variables explicatives et les vraies classes
X_validation = data["X_validation"]
y_validation = np.asarray(data["y_validation"])

# Récupérer les montants originaux des transactions
amount_validation = np.asarray(data["amount_validation"])

# Vérifier la cohérence des dimensions
if not (
    len(X_validation)
    == len(y_validation)
    == len(amount_validation)
):
    raise ValueError(
        "Les dimensions des données de validation ne correspondent pas."
    )

print("Dimensions validation :", X_validation.shape)
print("Nombre de transactions :", len(y_validation))
print("Nombre de fraudes :", int(np.sum(y_validation == 1)))


# ------------------------------------------------------------
# 3. PARAMETRES ECONOMIQUES DU MARCHAND
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("PARAMETRES ECONOMIQUES")
print("=" * 65)

# Coût fixe d'une vérification manuelle
# Valeur expérimentale à remplacer par celle du marchand
review_fee = float(
    input("Coût fixe d'une vérification manuelle : ")
)

# Fraction du montant perdue lorsqu'une transaction
# légitime est refusée à tort
false_refusal_rate = float(
    input(
        "Fraction du montant perdue en cas de faux refus (ex: 0.2) : "
    )
)

# Vérifier la validité des paramètres économiques
if review_fee < 0:
    raise ValueError(
        "Le coût de vérification doit être positif ou nul."
    )

if not 0 <= false_refusal_rate <= 1:
    raise ValueError(
        "La fraction doit être comprise entre 0 et 1."
    )


# ------------------------------------------------------------
# 4. FONCTION DE CALCUL DU COUT TOTAL
# ------------------------------------------------------------

def calculate_total_cost(
    y_true,
    amounts,
    probabilities,
    threshold_review,
    threshold_refuse,
    review_fee,
    false_refusal_rate
):
    """
    Calcule le coût économique total pour une combinaison
    de deux seuils de décision.

    ACCEPT :
        Une fraude acceptée coûte le montant de la transaction.

    REVIEW :
        Toute transaction envoyée en vérification coûte
        le montant fixe review_fee.

    REFUSE :
        Une transaction légitime refusée coûte une fraction
        de son montant.

    Remarque :
        Le sujet ne précise pas de coût pour une fraude refusée.
        Ce modèle simplifié considère donc ce coût égal à zéro.
    """

    # Identifier les transactions acceptées
    accepted = probabilities < threshold_review

    # Identifier les transactions envoyées en vérification
    reviewed = (
        (probabilities >= threshold_review)
        & (probabilities < threshold_refuse)
    )

    # Identifier les transactions refusées
    refused = probabilities >= threshold_refuse

    # Calculer le coût des fraudes acceptées
    cost_accepted_fraud = np.sum(
        amounts[(y_true == 1) & accepted]
    )

    # Calculer le coût des vérifications manuelles
    cost_review = np.sum(reviewed) * review_fee

    # Calculer le coût des faux refus
    cost_false_refusal = np.sum(
        amounts[(y_true == 0) & refused]
    ) * false_refusal_rate

    # Calculer le coût total
    total_cost = (
        cost_accepted_fraud
        + cost_review
        + cost_false_refusal
    )

    # Construire le tableau des décisions finales
    decisions = np.full(
        len(probabilities),
        "Accept",
        dtype=object
    )

    decisions[reviewed] = "Review"
    decisions[refused] = "Refuse"

    return total_cost, decisions


# ------------------------------------------------------------
# 5. CHARGEMENT DU MODELE ET CALCUL DES PROBABILITES
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("CHARGEMENT DU MODELE")
print("=" * 65)

# Charger le modèle Random Forest entraîné sans SMOTE
model = joblib.load(MODEL_PATH)

print("Modèle chargé : Random Forest Sans SMOTE")

# Calculer la probabilité de fraude pour chaque transaction
probabilities = model.predict_proba(X_validation)[:, 1]

print("Probabilités calculées :", len(probabilities))


# ------------------------------------------------------------
# 6. RECHERCHE DES DEUX SEUILS OPTIMAUX
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("OPTIMISATION DES SEUILS")
print("=" * 65)

# Créer une grille de seuils entre 0 et 1
# avec un pas de 0.01
thresholds = np.arange(0.0, 1.01, 0.01)

# Initialiser les meilleures valeurs
best_cost = float("inf")
best_review_threshold = None
best_refuse_threshold = None
best_decisions = None

# Tester toutes les combinaisons de seuils possibles
for threshold_review in thresholds:

    for threshold_refuse in thresholds:

        # Le seuil de refus doit être supérieur
        # au seuil de vérification
        if threshold_review >= threshold_refuse:
            continue

        # Calculer le coût total pour cette combinaison
        total_cost, decisions = calculate_total_cost(
            y_true=y_validation,
            amounts=amount_validation,
            probabilities=probabilities,
            threshold_review=threshold_review,
            threshold_refuse=threshold_refuse,
            review_fee=review_fee,
            false_refusal_rate=false_refusal_rate
        )

        # Garder la combinaison ayant le coût minimal
        if total_cost < best_cost:

            best_cost = total_cost
            best_review_threshold = threshold_review
            best_refuse_threshold = threshold_refuse
            best_decisions = decisions.copy()


# Vérifier que l'optimisation a trouvé une solution
if best_decisions is None:
    raise RuntimeError(
        "Aucune combinaison de seuils n'a été trouvée."
    )


# ------------------------------------------------------------
# 7. AFFICHAGE DES MEILLEURS RESULTATS
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("MEILLEURS RESULTATS")
print("=" * 65)

print(
    f"Seuil de vérification : {best_review_threshold:.2f}"
)

print(
    f"Seuil de refus        : {best_refuse_threshold:.2f}"
)

print(
    f"Coût total minimal    : {best_cost:.2f}"
)

# Calculer le nombre de transactions pour chaque décision
unique_decisions, counts = np.unique(
    best_decisions,
    return_counts=True
)

print("\nRépartition des décisions :")

for decision, count in zip(unique_decisions, counts):
    print(f"{decision:<10} : {count}")


# ------------------------------------------------------------
# 8. ANALYSE DETAILLEE DES DECISIONS
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("ANALYSE DETAILLEE DES DECISIONS")
print("=" * 65)

# Construire un tableau croisé entre la classe réelle
# et la décision prise par le système
analyse = pd.crosstab(
    pd.Series(y_validation, name="Classe réelle"),
    pd.Series(best_decisions, name="Décision"),
    margins=True
)

print("\nRépartition selon la classe réelle :")
print(analyse)

# Identifier les fraudes acceptées
fraudes_acceptees = np.sum(
    (y_validation == 1)
    & (best_decisions == "Accept")
)

# Identifier les fraudes envoyées en vérification
fraudes_en_review = np.sum(
    (y_validation == 1)
    & (best_decisions == "Review")
)

# Identifier les fraudes refusées
fraudes_refusees = np.sum(
    (y_validation == 1)
    & (best_decisions == "Refuse")
)

# Identifier les transactions légitimes refusées à tort
faux_refus = np.sum(
    (y_validation == 0)
    & (best_decisions == "Refuse")
)

print("\nDétail des fraudes :")
print("Fraudes acceptées :", fraudes_acceptees)
print("Fraudes en review :", fraudes_en_review)
print("Fraudes refusées  :", fraudes_refusees)
print("Faux refus        :", faux_refus)


# ------------------------------------------------------------
# 9. SAUVEGARDE DES RESULTATS
# ------------------------------------------------------------

# Créer un tableau contenant les paramètres optimaux
results = pd.DataFrame([{
    "Modele": "Random Forest Sans SMOTE",
    "Threshold_Review": best_review_threshold,
    "Threshold_Refuse": best_refuse_threshold,
    "Review_Fee": review_fee,
    "False_Refusal_Rate": false_refusal_rate,
    "Total_Cost": best_cost
}])

# Définir le chemin du fichier CSV
results_path = OUTPUT_DIR / "optimal_thresholds.csv"

# Enregistrer les résultats
results.to_csv(results_path, index=False)

print("\nRésultats sauvegardés dans :", results_path)

print("\nOptimisation terminée avec succès.")
