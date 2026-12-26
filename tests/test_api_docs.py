"""The generated API reference stays current and complete."""

from __future__ import annotations

from pathlib import Path

import green_line
from green_line import api_docs

REPO = Path(__file__).resolve().parents[1]


def test_committed_api_reference_is_current():
    assert api_docs.api_docs_current(REPO)


def test_generated_reference_covers_public_exports_and_scripts():
    text = api_docs.generate_api_docs(REPO)
    assert "Generated-by-hand starting point" not in text
    assert f"Package version: `{green_line.__version__}`" in text
    for name in green_line.__all__:
        assert f"`{name}`" in text, name
    for script in sorted((REPO / "scripts").glob("*.py")):
        assert f"`scripts/{script.name}`" in text, script.name
    for module in ("green_line", "green_line.evidence", "green_line.figures"):
        assert f"## `{module}`" in text, module


def test_api_docs_check_rejects_a_stale_reference(tmp_path):
    stale = tmp_path / "index.md"
    stale.write_text("# stale\n", encoding="utf-8")
    assert not api_docs.api_docs_current(REPO, path=stale)
