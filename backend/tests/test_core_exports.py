from app.core.redis import close_redis


def test_close_redis_is_importable() -> None:
    assert callable(close_redis)


def test_core_exports_are_importable() -> None:
    from app.core import close_db, close_redis, init_db

    _ = (close_redis, init_db)
    assert callable(close_db)
