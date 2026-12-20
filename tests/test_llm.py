from types import SimpleNamespace

import pytest

from app.llm import LLMClient


class FakeModels:
    def generate_content(self, **kwargs):
        self.last_kwargs = kwargs

        return SimpleNamespace(
            text="pong",
            usage_metadata=SimpleNamespace(
                prompt_token_count=7,
                candidates_token_count=2,
            ),
        )


def make_client():
    client = LLMClient(
        api_key="test-key",
        model="test-model",
    )

    fake = FakeModels()
    client._client = SimpleNamespace(models=fake)

    return client, fake


def test_chat_returns_text_and_usage():
    client, _ = make_client()

    resp = client.chat([
        {"role": "user", "content": "ping"}
    ])

    assert resp.text == "pong"
    assert resp.prompt_tokens == 7
    assert resp.completion_tokens == 2
    assert resp.model == "test-model"


def test_json_mode_sets_response_format():
    client, fake = make_client()

    client.chat(
        [{"role": "user", "content": "x"}],
        json_mode=True,
    )

    assert (
        fake.last_kwargs["config"].response_mime_type
        == "application/json"
    )


def test_missing_key_raises(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    monkeypatch.setattr(
        "app.llm.get_settings",
        lambda: SimpleNamespace(gemini_api_key=""),
    )

    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        LLMClient(api_key="")