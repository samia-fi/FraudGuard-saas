from src.models.inference_service import predict_transaction, FEATURE_NAMES


# ============================================================
# 1. Préparation d'une transaction valide
# ============================================================

# Créer une transaction avec des valeurs numériques.
transaction = {
    feature: 0.0
    for feature in FEATURE_NAMES
}


# ============================================================
# 2. Test des variables manquantes
# ============================================================

print("===== TEST 1 : VARIABLES MANQUANTES =====")

try:
    predict_transaction({"Amount": 100.0})

except ValueError as error:
    print("Erreur détectée correctement :")
    print(error)


# ============================================================
# 3. Test des valeurs invalides
# ============================================================

print("\n===== TEST 2 : VALEURS INVALIDES =====")

transaction_invalid = transaction.copy()

# Introduire une valeur infinie pour tester la validation.
transaction_invalid[FEATURE_NAMES[0]] = float("inf")

try:
    predict_transaction(transaction_invalid)

except ValueError as error:
    print("Erreur détectée correctement :")
    print(error)


# ============================================================
# 4. Test d'une transaction valide
# ============================================================

print("\n===== TEST 3 : TRANSACTION VALIDE =====")

result = predict_transaction(transaction)

print("Probabilité :", result["fraud_probability"])
print("Décision :", result["decision"])

print("\nTous les tests sont terminés.")