from app.models.user import User


def test_user_model_has_email_column() -> None:
    assert hasattr(User, "email")
