"""CLI entrypoint. Usage: python -m app.main "Your topic" """
import argparse
from pathlib import Path

from app import db
from app.agents.writer import WriterAgent


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="AI Research Assistant Team")
    parser.add_argument("topic", help="Topic to write a report about")
    parser.add_argument("--notes-file", default="data/sample_notes.txt")
    parser.add_argument("--out", default="outputs/report.md")
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    notes = Path(args.notes_file).read_text(encoding="utf-8")

    run_id = db.start_run(args.topic)
    try:
        writer = WriterAgent(run_id=run_id)
        result = writer.write(args.topic, notes)
        db.finish_run(run_id, "completed")
    except Exception:
        db.finish_run(run_id, "failed")
        raise

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(result.output, encoding="utf-8")
    print(
        f"Run #{run_id}: report written to {out} "
        f"({result.prompt_tokens}+{result.completion_tokens} tokens, {result.latency_s:.1f}s)"
    )


if __name__ == "__main__":
    main()