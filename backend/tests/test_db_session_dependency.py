from app.db import session as db_session


def test_get_db_session_symbol_exists() -> None:
    assert callable(db_session.get_db_session)
