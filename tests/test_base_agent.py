from app.agents.base import BaseAgent
from tests.fakes import FakeLLM


def test_run_returns_output_and_remembers():
    agent = BaseAgent(llm=FakeLLM(["hello"]))
    result = agent.run("hi")
    assert result.output == "hello"
    assert result.agent == "base"
    assert len(agent.memory) == 2


def test_system_prompt_is_first_message():
    llm = FakeLLM(["ok"])
    agent = BaseAgent(llm=llm)
    agent.run("task")
    assert llm.calls[0]["messages"][0]["role"] == "system"


def test_memory_is_trimmed():
    agent = BaseAgent(llm=FakeLLM(["ok"]))
    agent.max_memory_messages = 4
    for i in range(5):
        agent.run(f"task {i}")
    assert len(agent.memory) == 4


def test_reset_memory():
    agent = BaseAgent(llm=FakeLLM(["ok"]))
    agent.run("x")
    agent.reset_memory()
    assert agent.memory == []