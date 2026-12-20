from app.agents.writer import WriterAgent
from tests.fakes import FakeLLM


def test_writer_puts_topic_and_notes_in_prompt():
    llm = FakeLLM(["# Report"])
    result = WriterAgent(llm=llm).write("UPI in rural India", "[1] a note")
    prompt = llm.calls[0]["messages"][-1]["content"]
    assert "UPI in rural India" in prompt
    assert "[1] a note" in prompt
    assert result.output == "# Report"
    assert result.agent == "writer"


def test_system_prompt_forbids_invention():
    assert "Never invent" in WriterAgent.system_prompt