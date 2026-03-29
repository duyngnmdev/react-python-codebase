from pathlib import Path


def test_alembic_ini_exists() -> None:
    assert Path(__file__).resolve().parent.parent.joinpath("alembic.ini").exists()
