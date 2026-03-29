from app.models.user import User


def test_models_importable() -> None:
    assert User.__tablename__ == "users"
