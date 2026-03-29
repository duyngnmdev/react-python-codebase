from __future__ import annotations

from openai import OpenAI

from app.core.settings import settings

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        if not settings.OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY_NOT_SET")
        _client = OpenAI(api_key=settings.OPENAI_API_KEY)
    return _client


def generate_text(prompt: str) -> str:
    client = _get_client()
    response = client.responses.create(
        model=settings.OPENAI_MODEL,
        input=[{"role": "user", "content": prompt}],
    )
    return response.output_text
