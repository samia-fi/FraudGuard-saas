"""Service d'IA : probabilité de fraude via le modèle .joblib, ou via un mock s'il est absent."""

import asyncio
import logging
import math
import warnings
from pathlib import Path

import joblib
import numpy as np

from app.config import settings

logger = logging.getLogger(__name__)

FEATURE_ORDER = ["Time"] + [f"V{i}" for i in range(1, 29)] + ["Amount"]


class AIService:
    """Le service qui calcule la probabilité de fraude d'une transaction."""

    def __init__(self) -> None:
        self._model = None
        self._model_name = "mock"

    def load(self) -> None:
        """Charge le modèle .joblib s'il existe ; sinon reste en mode mock."""
        chemin = Path(settings.AI_MODEL_PATH)

        if not chemin.exists():
            logger.warning(
                "Modèle IA introuvable (%s) : utilisation du MOCK.", chemin
            )
            return

        try:
            modele = joblib.load(chemin)
            if not hasattr(modele, "predict_proba"):
                raise ValueError("le modèle n'a pas de méthode predict_proba")

            self._model = modele
            self._predict_modele(dict.fromkeys(FEATURE_ORDER, 0.0))
            self._model_name = chemin.name
            logger.info("Modèle IA chargé : %s", chemin.name)
        except Exception as erreur:
            self._model = None
            self._model_name = "mock"
            logger.error(
                "Échec du chargement du modèle IA (%s) : %s. Utilisation du MOCK.",
                chemin, erreur,
            )

    @property
    def is_mock(self) -> bool:
        """True si le service utilise le faux modèle (aucun .joblib chargé)."""
        return self._model is None

    @property
    def model_name(self) -> str:
        """Nom du modèle actif ("mock" ou le nom du fichier .joblib)."""
        return self._model_name

    async def predict(self, features: dict[str, float]) -> float:
        """Calcule la probabilité de fraude d'une transaction."""
        if self._model is None:
            return self._predict_mock(features)
        return await asyncio.to_thread(self._predict_modele, features)

    def _predict_modele(self, features: dict[str, float]) -> float:
        """Calcule le score avec le modèle scikit-learn chargé."""
        modele = self._model
        noms_colonnes = getattr(modele, "feature_names_in_", None)
        ordre = list(noms_colonnes) if noms_colonnes is not None else FEATURE_ORDER

        ligne = [float(features[nom]) for nom in ordre]

        if noms_colonnes is not None:
            import pandas as pd
            entree = pd.DataFrame([ligne], columns=ordre)
        else:
            entree = np.array([ligne])

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            probabilites = modele.predict_proba(entree)[0]

        classes = list(getattr(modele, "classes_", [0, 1]))
        indice_fraude = classes.index(1) if 1 in classes else 1
        score = float(probabilites[indice_fraude])

        return min(1.0, max(0.0, score))

    def _predict_mock(self, features: dict[str, float]) -> float:
        """Simule un score de fraude réaliste, sans aucun modèle entraîné."""
        risque = (
            -0.45 * features["V14"]
            - 0.25 * features["V12"]
            - 0.25 * features["V10"]
            - 0.20 * features["V17"]
            + 0.30 * features["V4"]
            + 0.20 * features["V11"]
            + 0.0002 * min(features["Amount"], 5000.0)
        )

        logit = -7.0 + risque
        logit = max(-30.0, min(30.0, logit))
        return 1.0 / (1.0 + math.exp(-logit))


ai_service = AIService()
