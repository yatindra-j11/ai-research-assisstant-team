import pytest

from app import db
from app.agents.base import BaseAgent
from tests.fakes import FakeLLM


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    monkeypatch.setenv("DB_PATH", str(path))
    return path


def test_run_lifecycle(db_path):
    run_id = db.start_run("topic A")
    db.finish_run(run_id, "completed")
    runs = db.get_runs()
    assert runs[0]["topic"] == "topic A"
    assert runs[0]["status"] == "completed"
    assert runs[0]["finished_at"] is not None


def test_log_and_get_steps(db_path):
    run_id = db.start_run("t")
    db.log_step(run_id, "writer", "in", "out", 10, 5, 0.5)
    steps = db.get_steps(run_id)
    assert len(steps) == 1
    assert steps[0]["agent"] == "writer"
    assert steps[0]["completion_tokens"] == 5


def test_agent_logs_step_when_run_id_set(db_path):
    run_id = db.start_run("t")
    BaseAgent(llm=FakeLLM(["hello"]), run_id=run_id).run("hi")
    steps = db.get_steps(run_id)
    assert len(steps) == 1
    assert steps[0]["output_text"] == "hello"


def test_agent_logs_error_and_reraises(db_path):
    class BrokenLLM:
        def chat(self, *args, **kwargs):
            raise ValueError("boom")

    run_id = db.start_run("t")
    with pytest.raises(ValueError):
        BaseAgent(llm=BrokenLLM(), run_id=run_id).run("hi")
    steps = db.get_steps(run_id)
    assert steps[0]["status"] == "error"
    assert steps[0]["error"] == "boom"


def test_agent_without_run_id_does_not_log(db_path):
    BaseAgent(llm=FakeLLM(["x"])).run("hi")
    assert db.get_runs() == []