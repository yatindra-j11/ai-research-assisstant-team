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
                thoughts_token_count=0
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

def test_thinking_tokens_are_counted():
    client, fake = make_client()
    fake.generate_content = lambda **kw: SimpleNamespace(
        text="ok",
        usage_metadata=SimpleNamespace(
            prompt_token_count=5, candidates_token_count=10, thoughts_token_count=40
        ),
    )
    assert client.chat([{"role": "user", "content": "x"}]).completion_tokens == 50


def test_thinking_level_in_config():
    client, fake = make_client()
    client.chat([{"role": "user", "content": "x"}])
    assert fake.last_kwargs["config"].thinking_config.thinking_level.value == "LOW"


def test_empty_response_raises_clear_error():
    client, fake = make_client()
    fake.generate_content = lambda **kw: SimpleNamespace(
        text=None, candidates=[SimpleNamespace(finish_reason="MAX_TOKENS")],
        usage_metadata=None,
    )
    with pytest.raises(RuntimeError, match="no text"):
        client.chat([{"role": "user", "content": "x"}])