import pytest
from fastapi.testclient import TestClient

import app.main as main
from app.core.config import Settings


@pytest.mark.parametrize("prefix", ["/api/v1", "/judge/v1"])
def test_health_endpoint(monkeypatch: pytest.MonkeyPatch, prefix: str) -> None:
    settings = Settings(
        _env_file=None,
        APP_ENV="test",
        LOG_LEVEL="INFO",
        API_V1_PREFIX=prefix,
        CORS_ORIGINS="",
    )
    monkeypatch.setattr(main, "get_settings", lambda: settings)

    with TestClient(main.create_app()) as client:
        response = client.get(f"{prefix}/health")
        assert client.get("/health").status_code == 404

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "mtg-judge-ai",
        "version": "0.1.0",
    }
