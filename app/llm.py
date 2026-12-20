"""Thin wrapper around the LLM provider.

Every agent talks to the model through this class, so swapping providers
later requires changes primarily in this file.
"""

import time
from dataclasses import dataclass

from google import genai
from google.genai import types

from app.config import get_settings


@dataclass
class LLMResponse:
    text: str
    prompt_tokens: int
    completion_tokens: int
    model: str
    latency_s: float


class LLMClient:
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
    ):
        settings = get_settings()
        key = api_key or settings.gemini_api_key

        if not key:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. "
                "Copy .env.example to .env and add your key."
            )

        self.settings = settings
        self.model = model or settings.model
        self._client = genai.Client(api_key=key)

    def chat(
        self,
        messages: list[dict],
        temperature: float | None = None,
        max_tokens: int | None = None,
        json_mode: bool = False,
    ) -> LLMResponse:

        contents = []
        system_messages = []

        # Convert messages into Gemini's format
        for message in messages:
            role = message["role"]
            content = message["content"]

            if role == "system":
                system_messages.append(content)
                continue

            contents.append(
                types.Content(
                    role="model" if role == "assistant" else "user",
                    parts=[
                        types.Part.from_text(text=content)
                    ],
                )
            )

        # Configure model generation
        config = types.GenerateContentConfig(
            temperature=(
                self.settings.temperature
                if temperature is None
                else temperature
            ),
            max_output_tokens=(
                self.settings.max_tokens
                if max_tokens is None
                else max_tokens
            ),
            system_instruction=(
                "\n\n".join(system_messages)
                if system_messages
                else None
            ),
            response_mime_type=(
                "application/json" if json_mode else "text/plain"
            ),
            # Gemini 3.x thinks by default and thinking tokens count toward
            # max_output_tokens, so keep thinking low to leave room for the answer.
            thinking_config=types.ThinkingConfig(
                thinking_level=self.settings.thinking_level
            ),
        )

        # Measure response latency
        start = time.perf_counter()

        response = self._client.models.generate_content(
            model=self.model,
            contents=contents,
            config=config,
        )

        latency = time.perf_counter() - start

        usage = response.usage_metadata
        text = response.text or ""

        if not text:
            finish = None
            if getattr(response, "candidates", None):
                finish = response.candidates[0].finish_reason
            raise RuntimeError(
                f"Gemini returned no text (finish_reason={finish}). "
                "Try raising LLM_MAX_TOKENS or lowering LLM_THINKING_LEVEL."
            )

        # Thinking tokens are billed as output but reported separately.
        completion = (
            ((usage.candidates_token_count or 0) + (usage.thoughts_token_count or 0))
            if usage else 0
        )

        return LLMResponse(
            text=text,
            prompt_tokens=(
                (usage.prompt_token_count or 0) if usage else 0
            ),
            completion_tokens=completion,
            model=self.model,
            latency_s=latency,
        )