import asyncio
import os
import sys
from pathlib import Path

import joblib
import pytest

from app.services.ai_service import AIService, AIUnavailableError, FEATURE_ORDER


ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "ai" / "saved_models"
MODEL_PATH = Path(
    os.environ.get("AI_MODEL_PATH") or ARTIFACTS / "random_forest_final.joblib"
)
SCALER_PATH = Path(
    os.environ.get("AI_SCALER_PATH") or ARTIFACTS / "standard_scaler.joblib"
)


def _fixture() -> dict[str, float]:
    return dict.fromkeys(FEATURE_ORDER, 0.0)


def test_real_artifacts_load_in_feature_order_and_match_standalone() -> None:
    service = AIService(
        MODEL_PATH,
        SCALER_PATH,
    )
    service.load()

    assert service.status == "model"
    assert service.is_ready is True
    assert service.is_mock is False
    assert list(service._model.feature_names_in_) == FEATURE_ORDER
    assert list(service._scaler.feature_names_in_) == FEATURE_ORDER
    assert service._model.n_features_in_ == service._scaler.n_features_in_ == 30

    actual = asyncio.run(service.predict(_fixture()))

    ai_path = next(
        (
            candidate
            for candidate in (ROOT / "ai", Path(__file__).resolve().parents[1] / "ai")
            if (candidate / "src" / "models" / "inference_service.py").is_file()
        ),
        None,
    )
    if ai_path is None:
        pytest.skip("Standalone inference source is not available in this environment")

    ai_path = str(ai_path)
    sys.path.insert(0, ai_path)
    try:
        from src.models.inference_service import predict_transaction

        standalone = predict_transaction(_fixture())["fraud_probability"]
    finally:
        sys.path.remove(ai_path)

    assert round(actual, 6) == standalone


@pytest.mark.parametrize("missing", ["model", "scaler"])
def test_missing_artifact_is_unavailable_and_never_uses_mock(
    tmp_path: Path, missing: str
) -> None:
    model_path = (
        tmp_path / "missing-model.joblib"
        if missing == "model"
        else MODEL_PATH
    )
    scaler_path = (
        tmp_path / "missing-scaler.joblib"
        if missing == "scaler"
        else SCALER_PATH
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
        SCALER_PATH,
    )
    service.load()

    assert service.status == "unavailable"
    assert service.is_ready is False
    with pytest.raises(AIUnavailableError):
        asyncio.run(service.predict(_fixture()))


def test_invalid_feature_values_are_rejected() -> None:
    service = AIService(
        MODEL_PATH,
        SCALER_PATH,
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
