from __future__ import annotations

from dataclasses import dataclass

from jinja2 import Template


@dataclass(frozen=True)
class RenderedEmail:
    subject: str
    text: str
    html: str


def render_welcome_email(email: str) -> RenderedEmail:
    subject = "Welcome"
    text = f"Welcome, {email}!"
    html = Template("<p>Welcome, <strong>{{ email }}</strong>!</p>").render(email=email)
    return RenderedEmail(subject=subject, text=text, html=html)
