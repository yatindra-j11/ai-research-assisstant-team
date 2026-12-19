from types import SimpleNamespace

import pytest

from app.llm import LLMClient


class FakeCompletions:
    def create(self, **kwargs):
        self.last_kwargs = kwargs
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="pong"))],
            usage=SimpleNamespace(prompt_tokens=7, completion_tokens=2),
        )


def make_client():
    client = LLMClient(api_key="test-key", model="test-model")
    fake = FakeCompletions()
    client._client = SimpleNamespace(chat=SimpleNamespace(completions=fake))
    return client, fake


def test_chat_returns_text_and_usage():
    client, _ = make_client()
    resp = client.chat([{"role": "user", "content": "ping"}])
    assert resp.text == "pong"
    assert resp.prompt_tokens == 7
    assert resp.completion_tokens == 2
    assert resp.model == "test-model"


def test_json_mode_sets_response_format():
    client, fake = make_client()
    client.chat([{"role": "user", "content": "x"}], json_mode=True)
    assert fake.last_kwargs["response_format"] == {"type": "json_object"}


def test_missing_key_raises(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(RuntimeError):
        LLMClient(api_key="")