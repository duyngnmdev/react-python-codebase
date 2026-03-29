from unittest.mock import MagicMock

import pytest

from app.services.llm_service import generate_text


def test_generate_text_returns_string(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_client = MagicMock()
    fake_resp = MagicMock()
    fake_resp.output_text = "hello"
    fake_client.responses.create.return_value = fake_resp

    monkeypatch.setattr("app.services.llm_service._get_client", lambda: fake_client)
    assert generate_text("hi") == "hello"
