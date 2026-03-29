from app.services.jwt_service import create_access_token, decode_token


def test_create_and_decode_access_token() -> None:
    token = create_access_token(subject="user_1")
    payload = decode_token(token)
    assert payload["sub"] == "user_1"
