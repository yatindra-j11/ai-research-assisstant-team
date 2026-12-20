"""BaseAgent: every agent has a name, a goal, a system prompt and short-term memory."""
from dataclasses import dataclass

from app import db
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

    def __init__(self, llm: LLMClient | None = None, run_id: int | None = None):
        self.llm = llm or LLMClient()
        self.run_id = run_id  # when set, every step is logged to SQLite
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

    def _log(self, task, output, prompt_tokens, completion_tokens, latency, status="ok", error=None):
        if self.run_id is None:
            return
        db.log_step(
            run_id=self.run_id,
            agent=self.name,
            input_text=task,
            output_text=output,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            latency_s=latency,
            status=status,
            error=error,
        )

    def run(self, task: str, json_mode: bool = False) -> AgentResult:
        messages = self.build_messages(task)
        try:
            response = self.llm.chat(messages, json_mode=json_mode)
        except Exception as exc:
            self._log(task, "", 0, 0, 0.0, status="error", error=str(exc))
            raise

        self.remember("user", task)
        self.remember("assistant", response.text)
        self._log(
            task, response.text, response.prompt_tokens,
            response.completion_tokens, response.latency_s,
        )
        return AgentResult(
            agent=self.name,
            output=response.text,
            prompt_tokens=response.prompt_tokens,
            completion_tokens=response.completion_tokens,
            latency_s=response.latency_s,
        )