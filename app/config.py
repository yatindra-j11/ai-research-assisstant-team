"""Central configuration. All settings come from environment variables."""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str
    model: str
    temperature: float
    max_tokens: int
    db_path: Path


def get_settings() -> Settings:
    """Read settings at call time so tests can override env vars."""
    return Settings(
        gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
        model=os.getenv("LLM_MODEL", "llama-3.3-70b-versatile"),
        temperature=float(os.getenv("LLM_TEMPERATURE", "0.3")),
        max_tokens=int(os.getenv("LLM_MAX_TOKENS", "1500")),
        db_path=Path(os.getenv("DB_PATH", str(BASE_DIR / "data" / "runs.db"))),
    )