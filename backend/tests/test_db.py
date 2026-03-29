import sqlalchemy as sa

from app.db.session import engine


def test_engine_is_async() -> None:
    assert isinstance(engine.url, sa.engine.URL)
    assert "asyncpg" in str(engine.url)
