"""Test doubles so unit tests never call the real API."""
from app.llm import LLMResponse


class FakeLLM:
    """Returns scripted responses in order, repeating the last one."""

    def __init__(self, responses: list[str] | None = None):
        self.responses = list(responses or ["fake response"])
        self.calls: list[dict] = []
        self.model = "fake-model"

    def chat(self, messages, temperature=None, max_tokens=None, json_mode=False):
        self.calls.append({"messages": messages, "json_mode": json_mode})
        text = self.responses.pop(0) if len(self.responses) > 1 else self.responses[0]
        return LLMResponse(
            text=text,
            prompt_tokens=10,
            completion_tokens=5,
            model=self.model,
            latency_s=0.01,
        )