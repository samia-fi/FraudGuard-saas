"""Chargement et inférence du modèle Random Forest de FraudGuard."""

import asyncio
import logging
import math
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler

from app.config import PROJECT_ROOT, settings

logger = logging.getLogger(__name__)

FEATURE_ORDER = ["Time"] + [f"V{i}" for i in range(1, 29)] + ["Amount"]


class AIUnavailableError(RuntimeError):
    """Raised when real inference was requested but the model is unavailable."""


class AIService:
    """Loads a model/scaler pair once and scores ordered transaction features."""

    def __init__(
        self,
        model_path: str | Path | None = None,
        scaler_path: str | Path | None = None,
        mode: str | None = None,
    ) -> None:
        self._model_path = self._resolve_path(model_path or settings.AI_MODEL_PATH)
        self._scaler_path = self._resolve_path(scaler_path or settings.AI_SCALER_PATH)
        self._mode = mode or settings.AI_MODE
        self._model: RandomForestClassifier | None = None
        self._scaler: StandardScaler | None = None
        self._status = "unavailable"
        self._model_name = "unavailable"
        self._error: str | None = None

    @staticmethod
    def _resolve_path(path: str | Path) -> Path:
        candidate = Path(path)
        return candidate if candidate.is_absolute() else PROJECT_ROOT / candidate

    def load(self) -> None:
        """Load and validate both artifacts; never silently switch to mock."""
        self._model = None
        self._scaler = None
        self._error = None

        if self._mode == "mock":
            self._status = "mock"
            self._model_name = "mock"
            logger.warning("Mode IA mock activé explicitement par AI_MODE=mock")
            return

        self._status = "unavailable"
        self._model_name = "unavailable"

        try:
            if not self._model_path.is_file():
                raise FileNotFoundError(f"Modèle introuvable : {self._model_path}")
            if not self._scaler_path.is_file():
                raise FileNotFoundError(f"Scaler introuvable : {self._scaler_path}")

            model = joblib.load(self._model_path)
            scaler = joblib.load(self._scaler_path)
            self._validate_artifacts(model, scaler)

            self._model = model
            self._scaler = scaler
            # Startup smoke check verifies the complete transform/predict path.
            self._predict_model(dict.fromkeys(FEATURE_ORDER, 0.0))
            self._status = "model"
            self._model_name = self._model_path.name
            logger.info(
                "Modèle IA chargé : %s (scaler : %s)",
                self._model_path,
                self._scaler_path,
            )
        except Exception as error:
            self._model = None
            self._scaler = None
            self._error = str(error)
            self._status = "unavailable"
            self._model_name = "unavailable"
            logger.exception("Chargement du modèle IA impossible")

    @staticmethod
    def _validate_artifacts(model: object, scaler: object) -> None:
        if not isinstance(model, RandomForestClassifier):
            raise TypeError("L'artefact modèle doit être un RandomForestClassifier")
        if not isinstance(scaler, StandardScaler):
            raise TypeError("L'artefact scaler doit être un StandardScaler")

        for label, artifact in (("modèle", model), ("scaler", scaler)):
            count = getattr(artifact, "n_features_in_", None)
            if count != len(FEATURE_ORDER):
                raise ValueError(
                    f"Le {label} doit attendre {len(FEATURE_ORDER)} variables, reçu : {count}"
                )

            names = getattr(artifact, "feature_names_in_", None)
            if names is None or list(names) != FEATURE_ORDER:
                raise ValueError(
                    f"Ordre des variables invalide dans le {label}; "
                    f"attendu : {FEATURE_ORDER}"
                )

        classes = list(getattr(model, "classes_", []))
        if 0 not in classes or 1 not in classes:
            raise ValueError("Le modèle doit contenir les classes 0 et 1")

    @property
    def status(self) -> str:
        """Current state: model, mock, or unavailable."""
        return self._status

    @property
    def is_ready(self) -> bool:
        """Only a loaded real model counts as ready for production scoring."""
        return self._status == "model"

    @property
    def is_mock(self) -> bool:
        return self._status == "mock"

    @property
    def model_name(self) -> str:
        return self._model_name

    async def predict(self, features: dict[str, float]) -> float:
        """Score a transaction or raise if real inference is unavailable."""
        if self._status == "mock":
            return self._predict_mock(features)
        if self._status != "model":
            raise AIUnavailableError("Le modèle de fraude n'est pas disponible")
        return await asyncio.to_thread(self._predict_model, features)

    def _predict_model(self, features: dict[str, float]) -> float:
        missing = [name for name in FEATURE_ORDER if name not in features]
        if missing:
            raise ValueError(f"Variables manquantes : {missing}")

        try:
            values = [float(features[name]) for name in FEATURE_ORDER]
        except (TypeError, ValueError) as error:
            raise ValueError("Les variables doivent être numériques") from error
        if not np.isfinite(values).all():
            raise ValueError("Les variables doivent être finies")

        model = self._model
        scaler = self._scaler
        if model is None or scaler is None:
            raise AIUnavailableError("Le modèle de fraude n'est pas disponible")

        frame = pd.DataFrame([values], columns=FEATURE_ORDER)
        scaled_values = scaler.transform(frame)
        scaled_frame = pd.DataFrame(scaled_values, columns=FEATURE_ORDER)
        probabilities = model.predict_proba(scaled_frame)[0]
        fraud_index = list(model.classes_).index(1)
        score = float(probabilities[fraud_index])
        return min(1.0, max(0.0, score))

    def _predict_mock(self, features: dict[str, float]) -> float:
        """Explicit development-only mock, clearly identified in readiness."""
        risk = (
            -0.45 * features["V14"]
            - 0.25 * features["V12"]
            - 0.25 * features["V10"]
            - 0.20 * features["V17"]
            + 0.30 * features["V4"]
            + 0.20 * features["V11"]
            + 0.0002 * min(features["Amount"], 5000.0)
        )
        logit = max(-30.0, min(30.0, -7.0 + risk))
        return 1.0 / (1.0 + math.exp(-logit))


ai_service = AIService()
