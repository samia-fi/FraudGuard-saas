import asyncio

import pytest
from fastapi.testclient import TestClient

import app.main as main


class FakeDatabaseSession:
    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        return False

    async def execute(self, statement):
        return None


class FakeEngine:
    async def dispose(self):
        return None


class FakeAIService:
    def __init__(self, status: str):
        self.status = status
        self.model_name = "random_forest_final.joblib" if status == "model" else status

    def load(self):
        return None

    @property
    def is_ready(self):
        return self.status == "model"

    @property
    def is_mock(self):
        return self.status == "mock"


async def _ok():
    return True


async def _wait_for_cancellation():
    await asyncio.Event().wait()


@pytest.mark.parametrize(
    ("ai_status", "expected_http", "expected_health"),
    [("model", 200, "ok"), ("mock", 503, "degrade"), ("unavailable", 503, "degrade")],
)
def test_health_reports_ai_readiness(
    monkeypatch: pytest.MonkeyPatch,
    ai_status: str,
    expected_http: int,
    expected_health: str,
) -> None:
    monkeypatch.setattr(main, "ai_service", FakeAIService(ai_status))
    monkeypatch.setattr(main, "AsyncSessionLocal", FakeDatabaseSession)
    monkeypatch.setattr(main, "engine", FakeEngine())
    monkeypatch.setattr(main, "close_redis", _ok)
    monkeypatch.setattr(main, "retry_pending_webhooks_loop", _wait_for_cancellation)
    monkeypatch.setattr(main.redis_client, "ping", _ok)

    with TestClient(main.app) as client:
        response = client.get("/health")

    assert response.status_code == expected_http
    assert response.json()["ai_status"] == ai_status
    assert response.json()["ai_ready"] is (ai_status == "model")
    assert response.json()["ai_mock"] is (ai_status == "mock")
    assert response.json()["status"] == expected_health
