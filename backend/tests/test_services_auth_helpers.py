from app.services.auth_service import is_valid_email


def test_is_valid_email() -> None:
    assert is_valid_email("a@b.com") is True
