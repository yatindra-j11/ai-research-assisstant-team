"""SQLite storage for runs and per-agent steps. Powers the review dashboard later."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from app.config import get_settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'running',
    started_at TEXT NOT NULL,
    finished_at TEXT
);
CREATE TABLE IF NOT EXISTS agent_steps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id INTEGER NOT NULL REFERENCES runs(id),
    agent TEXT NOT NULL,
    input_text TEXT,
    output_text TEXT,
    prompt_tokens INTEGER DEFAULT 0,
    completion_tokens INTEGER DEFAULT 0,
    latency_s REAL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'ok',
    error TEXT,
    created_at TEXT NOT NULL
);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@contextmanager
def connect(db_path: str | Path | None = None):
    path = Path(db_path or get_settings().db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript(SCHEMA)  # safe to repeat: uses IF NOT EXISTS
        yield conn
        conn.commit()
    finally:
        conn.close()


def start_run(topic: str, db_path=None) -> int:
    with connect(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO runs (topic, status, started_at) VALUES (?, 'running', ?)",
            (topic, _now()),
        )
        return cur.lastrowid


def finish_run(run_id: int, status: str, db_path=None) -> None:
    with connect(db_path) as conn:
        conn.execute(
            "UPDATE runs SET status = ?, finished_at = ? WHERE id = ?",
            (status, _now(), run_id),
        )


def log_step(
    run_id: int,
    agent: str,
    input_text: str,
    output_text: str,
    prompt_tokens: int = 0,
    completion_tokens: int = 0,
    latency_s: float = 0.0,
    status: str = "ok",
    error: str | None = None,
    db_path=None,
) -> None:
    with connect(db_path) as conn:
        conn.execute(
            """INSERT INTO agent_steps
               (run_id, agent, input_text, output_text, prompt_tokens,
                completion_tokens, latency_s, status, error, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (run_id, agent, input_text, output_text, prompt_tokens,
             completion_tokens, latency_s, status, error, _now()),
        )


def get_steps(run_id: int, db_path=None) -> list[dict]:
    with connect(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM agent_steps WHERE run_id = ? ORDER BY id", (run_id,)
        ).fetchall()
        return [dict(r) for r in rows]


def get_runs(db_path=None) -> list[dict]:
    with connect(db_path) as conn:
        rows = conn.execute("SELECT * FROM runs ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]