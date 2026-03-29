from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Any

from app.db.session import get_db_session

from app.main import app


class _FakeResult:
    def scalar_one_or_none(self) -> None:
        return None


class _FakeSession:
    async def execute(self, *args: Any, **kwargs: Any) -> _FakeResult:
        return _FakeResult()

    async def commit(self) -> None:
        return None

    async def refresh(self, *args: Any, **kwargs: Any) -> None:
        return None

    def add(self, *args: Any, **kwargs: Any) -> None:
        return None


async def _override_get_db_session() -> AsyncGenerator[_FakeSession, None]:
    yield _FakeSession()


def test_auth_login_is_v1_only_and_refresh_removed() -> None:
    app.dependency_overrides[get_db_session] = _override_get_db_session
    try:
        from fastapi.testclient import TestClient

        client = TestClient(app)
        response = client.post("/api/v1/auth/login", json={"email": "a@b.com", "password": "pw"})
        assert response.status_code in (200, 401)
        assert "set-cookie" not in {key.lower() for key in response.headers.keys()}
        assert client.post("/api/v1/auth/refresh").status_code == 404
        legacy_response = client.post(
            "/api/auth/login",
            json={"email": "a@b.com", "password": "pw"},
        )
        assert legacy_response.status_code == 404
    finally:
        app.dependency_overrides.pop(get_db_session, None)
