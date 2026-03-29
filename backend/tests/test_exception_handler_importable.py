from app.exceptions.handlers import install_exception_handlers


def test_install_exception_handlers_callable() -> None:
    assert callable(install_exception_handlers)
