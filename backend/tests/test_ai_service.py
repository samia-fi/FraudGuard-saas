import asyncio
import sys
from pathlib import Path

import joblib
import pytest

from app.services.ai_service import AIService, AIUnavailableError, FEATURE_ORDER


ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "ai" / "saved_models"


def _fixture() -> dict[str, float]:
    return dict.fromkeys(FEATURE_ORDER, 0.0)


def test_real_artifacts_load_in_feature_order_and_match_standalone() -> None:
    service = AIService(
        ARTIFACTS / "random_forest_final.joblib",
        ARTIFACTS / "standard_scaler.joblib",
    )
    service.load()

    assert service.status == "model"
    assert service.is_ready is True
    assert service.is_mock is False
    assert list(service._model.feature_names_in_) == FEATURE_ORDER
    assert list(service._scaler.feature_names_in_) == FEATURE_ORDER
    assert service._model.n_features_in_ == service._scaler.n_features_in_ == 30

    ai_path = str(ROOT / "ai")
    sys.path.insert(0, ai_path)
    try:
        from src.models.inference_service import predict_transaction

        standalone = predict_transaction(_fixture())["fraud_probability"]
    finally:
        sys.path.remove(ai_path)

    actual = asyncio.run(service.predict(_fixture()))
    assert round(actual, 6) == standalone


@pytest.mark.parametrize("missing", ["model", "scaler"])
def test_missing_artifact_is_unavailable_and_never_uses_mock(
    tmp_path: Path, missing: str
) -> None:
    model_path = (
        tmp_path / "missing-model.joblib"
        if missing == "model"
        else ARTIFACTS / "random_forest_final.joblib"
    )
    scaler_path = (
        tmp_path / "missing-scaler.joblib"
        if missing == "scaler"
        else ARTIFACTS / "standard_scaler.joblib"
    )
    service = AIService(model_path, scaler_path)
    service.load()

    assert service.status == "unavailable"
    assert service.is_ready is False
    assert service.is_mock is False
    with pytest.raises(AIUnavailableError):
        asyncio.run(service.predict(_fixture()))


def test_incompatible_artifact_is_unavailable(tmp_path: Path) -> None:
    incompatible_model = tmp_path / "not-a-model.joblib"
    joblib.dump({"not": "a classifier"}, incompatible_model)
    service = AIService(
        incompatible_model,
        ARTIFACTS / "standard_scaler.joblib",
    )
    service.load()

    assert service.status == "unavailable"
    assert service.is_ready is False
    with pytest.raises(AIUnavailableError):
        asyncio.run(service.predict(_fixture()))


def test_invalid_feature_values_are_rejected() -> None:
    service = AIService(
        ARTIFACTS / "random_forest_final.joblib",
        ARTIFACTS / "standard_scaler.joblib",
    )
    service.load()
    fixture = _fixture()
    fixture["V1"] = float("nan")

    with pytest.raises(ValueError, match="finies"):
        service._predict_model(fixture)


def test_mock_mode_is_explicit_and_identified() -> None:
    service = AIService(mode="mock")
    service.load()

    assert service.status == "mock"
    assert service.is_ready is False
    assert service.is_mock is True
