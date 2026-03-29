from app.schemas.auth import LoginRequest


def test_login_request() -> None:
    req = LoginRequest(email="a@b.com", password="pw")
    assert req.email == "a@b.com"
