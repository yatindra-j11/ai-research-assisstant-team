from app.config import get_settings


def test_defaults(monkeypatch):
    for key in ("LLM_MODEL", "LLM_TEMPERATURE", "LLM_MAX_TOKENS", "DB_PATH"):
        monkeypatch.delenv(key, raising=False)
    s = get_settings()
    assert s.model == "gemini-3.5-flash"
    assert s.max_tokens == 4000
    assert s.db_path.name == "runs.db"


def test_env_override(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "custom-model")
    assert get_settings().model == "custom-model"