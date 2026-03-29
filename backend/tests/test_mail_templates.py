from app.services.mail_service import render_welcome_email


def test_render_welcome_email_contains_email() -> None:
    out = render_welcome_email("a@b.com")
    assert "a@b.com" in out.text
