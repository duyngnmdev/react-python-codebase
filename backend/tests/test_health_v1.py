from fastapi.testclient import TestClient

from app.main import app


def test_health_v1_ok(monkeypatch) -> None:
    from app.api.v1.routers import health as health_router
    from app.core.settings import settings

    async def ok() -> bool:
        return True

    monkeypatch.setattr(health_router, "check_db_status", ok)
    monkeypatch.setattr(health_router, "check_redis_status", ok)

    client = TestClient(app)
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "healthy"
    assert body["app_name"] == settings.APP_NAME
    assert body["version"] == settings.APP_VERSION
    assert body["environment"] == settings.ENVIRONMENT
    assert body["db_connected"] is True
    assert body["redis_connected"] is True


def test_health_v1_unhealthy_returns_503(monkeypatch) -> None:
    from app.api.v1.routers import health as health_router

    async def db_down() -> bool:
        return False

    async def redis_ok() -> bool:
        return True

    monkeypatch.setattr(health_router, "check_db_status", db_down)
    monkeypatch.setattr(health_router, "check_redis_status", redis_ok)

    client = TestClient(app)
    r = client.get("/api/v1/health")
    assert r.status_code == 503
    body = r.json()
    assert body["status"] == "unhealthy"
    assert body["db_connected"] is False
    assert body["redis_connected"] is True
