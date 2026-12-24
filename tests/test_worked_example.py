"""The manuscript's worked example is derived from the running evaluator."""

from __future__ import annotations

from pathlib import Path

from green_line.examples import worked_prose

ROOT = Path(__file__).resolve().parent.parent
MANUSCRIPT = ROOT / "docs" / "manuscript" / "04_examples.md"
HEADING = "## A worked read"


def _worked_section() -> str:
    text = MANUSCRIPT.read_text(encoding="utf-8")
    start = text.index(HEADING) + len(HEADING)
    end = text.index("\n## ", start)
    return text[start:end].strip()


def test_manuscript_worked_example_matches_derived_prose() -> None:
    assert _worked_section() == worked_prose().strip()
