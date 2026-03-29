from app.services.auth_service import hash_password, verify_password


def test_hash_and_verify_password() -> None:
    hashed = hash_password("pw")
    assert verify_password("pw", hashed) is True
