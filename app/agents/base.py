"""BaseAgent: every agent has a name, a goal, a system prompt and short-term memory."""
from dataclasses import dataclass

from app.llm import LLMClient


@dataclass
class AgentResult:
    agent: str
    output: str
    prompt_tokens: int
    completion_tokens: int
    latency_s: float


class BaseAgent:
    name = "base"
    goal = "Be a helpful assistant."
    system_prompt = "You are a helpful assistant."
    max_memory_messages = 10  # keep context small (see Context Engineering later)

    def __init__(self, llm: LLMClient | None = None):
        self.llm = llm or LLMClient()
        self.memory: list[dict] = []

    def build_messages(self, task: str) -> list[dict]:
        return [
            {"role": "system", "content": self.system_prompt},
            *self.memory,
            {"role": "user", "content": task},
        ]

    def remember(self, role: str, content: str) -> None:
        self.memory.append({"role": role, "content": content})
        self.memory = self.memory[-self.max_memory_messages :]

    def reset_memory(self) -> None:
        self.memory = []

    def run(self, task: str, json_mode: bool = False) -> AgentResult:
        messages = self.build_messages(task)
        response = self.llm.chat(messages, json_mode=json_mode)
        self.remember("user", task)
        self.remember("assistant", response.text)
        return AgentResult(
            agent=self.name,
            output=response.text,
            prompt_tokens=response.prompt_tokens,
            completion_tokens=response.completion_tokens,
            latency_s=response.latency_s,
        )