from app.repositories.user import get_user_by_email


def test_repositories_importable() -> None:
    assert callable(get_user_by_email)
