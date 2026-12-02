"""
Fichier : test_inference_service.py

Rôle :
Ce fichier contient les tests automatiques du service d'inférence.

Objectifs :
- Vérifier le fonctionnement avec une transaction valide.
- Vérifier la gestion des caractéristiques manquantes.
- Tester les valeurs NaN et infinies.
- Vérifier la configuration des seuils.
- Tester les trois décisions possibles : ACCEPT, REVIEW et REFUSE.

Bibliothèque principale :
- Pytest : exécution des tests automatiques.

Résultat :
Les huit tests réalisés ont réussi.

Ces tests permettent de vérifier que le service d'inférence
fonctionne conformément au comportement attendu.
"""

import pytest

from src.models.inference_service import (
    predict_transaction,
    FEATURE_NAMES,
    THRESHOLD_REVIEW,
    THRESHOLD_REFUSE
)


# ============================================================
# 1. Préparation d'une transaction valide
# ============================================================

@pytest.fixture
def valid_transaction():
    """
    Crée une transaction contenant toutes les variables
    attendues par le modèle.
    """

    return {
        feature: 0.0
        for feature in FEATURE_NAMES
    }


# ============================================================
# 2. Test d'une transaction valide
# ============================================================

def test_valid_transaction(valid_transaction):
    """Vérifie que le modèle retourne une réponse valide."""

    result = predict_transaction(valid_transaction)

    assert "fraud_probability" in result
    assert "decision" in result

    assert 0 <= result["fraud_probability"] <= 1

    assert result["decision"] in [
        "ACCEPT",
        "REVIEW",
        "REFUSE"
    ]


# ============================================================
# 3. Test des variables manquantes
# ============================================================

def test_missing_features():
    """Vérifie que les variables manquantes sont détectées."""

    transaction = {"Amount": 100.0}

    with pytest.raises(ValueError, match="Variables manquantes"):
        predict_transaction(transaction)


# ============================================================
# 4. Test des valeurs infinies
# ============================================================

def test_infinite_values(valid_transaction):
    """Vérifie le rejet des valeurs infinies."""

    transaction = valid_transaction.copy()

    transaction[FEATURE_NAMES[0]] = float("inf")

    with pytest.raises(ValueError, match="valeurs invalides"):
        predict_transaction(transaction)


# ============================================================
# 5. Test des valeurs NaN
# ============================================================

def test_nan_values(valid_transaction):
    """Vérifie le rejet des valeurs NaN."""

    transaction = valid_transaction.copy()

    transaction[FEATURE_NAMES[0]] = float("nan")

    with pytest.raises(ValueError, match="valeurs invalides"):
        predict_transaction(transaction)


# ============================================================
# 6. Test de la cohérence des seuils
# ============================================================

def test_threshold_configuration():
    """Vérifie la configuration des deux seuils."""

    assert 0 <= THRESHOLD_REVIEW <= 1
    assert 0 <= THRESHOLD_REFUSE <= 1

    assert THRESHOLD_REVIEW < THRESHOLD_REFUSE

# ============================================================
# 7. Tests des trois décisions métier
# ============================================================

import numpy as np

from src.models import inference_service


def test_accept_decision(valid_transaction, monkeypatch):
    """Vérifie la décision ACCEPT."""

    # Simuler une probabilité de fraude égale à 10 %.
    monkeypatch.setattr(
        inference_service.model,
        "predict_proba",
        lambda X: np.array([[0.90, 0.10]])
    )

    result = predict_transaction(valid_transaction)

    assert result["decision"] == "ACCEPT"


def test_review_decision(valid_transaction, monkeypatch):
    """Vérifie la décision REVIEW."""

    # Simuler une probabilité de fraude égale à 50 %.
    monkeypatch.setattr(
        inference_service.model,
        "predict_proba",
        lambda X: np.array([[0.50, 0.50]])
    )

    result = predict_transaction(valid_transaction)

    assert result["decision"] == "REVIEW"


def test_refuse_decision(valid_transaction, monkeypatch):
    """Vérifie la décision REFUSE."""

    # Simuler une probabilité de fraude égale à 90 %.
    monkeypatch.setattr(
        inference_service.model,
        "predict_proba",
        lambda X: np.array([[0.10, 0.90]])
    )

    result = predict_transaction(valid_transaction)

    assert result["decision"] == "REFUSE"