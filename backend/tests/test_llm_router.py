from app.schemas.llm import GenerateRequest


def test_generate_request_prompt() -> None:
    req = GenerateRequest(prompt="hi")
    assert req.prompt == "hi"
