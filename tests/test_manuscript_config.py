"""The manuscript config lists only the eight real authored sections."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANUSCRIPT = ROOT / "docs" / "manuscript"
PLACEHOLDER = re.compile(r"\{\{[^{}]+\}\}|<<[A-Z][A-Z0-9_]+>>")


def _configured_files() -> list[str]:
    config = (MANUSCRIPT / "config.yaml").read_text(encoding="utf-8")
    lines = config.splitlines()
    start = lines.index("files:") + 1
    files: list[str] = []
    for line in lines[start:]:
        if line and not line.startswith((" ", "\t")):
            break
        stripped = line.strip()
        if stripped.startswith("- "):
            files.append(stripped[2:].strip())
    return files


def test_config_files_match_the_manuscript_index() -> None:
    readme = (MANUSCRIPT / "README.md").read_text(encoding="utf-8")
    indexed = re.findall(r"^\d+\. \[[^\]]+\]\(([^)]+)\)$", readme, re.MULTILINE)
    assert indexed
    configured = _configured_files()
    assert configured == indexed
    assert len(configured) == 8


def test_config_lists_no_stub_or_status_documents() -> None:
    configured = _configured_files()
    for removed in (
        "02_methods.md",
        "03_results.md",
        "04_discussion.md",
        "MANUSCRIPT_STATUS.md",
    ):
        assert removed not in configured
        if removed != "MANUSCRIPT_STATUS.md":
            assert not (MANUSCRIPT / removed).exists()


def test_listed_sections_exist_nonempty_and_have_no_placeholders() -> None:
    for name in _configured_files():
        path = MANUSCRIPT / name
        assert path.is_file(), name
        text = path.read_text(encoding="utf-8")
        assert text.strip(), name
        assert not PLACEHOLDER.search(text), name


def test_no_unreferenced_section_stubs_remain() -> None:
    configured = set(_configured_files())
    docs = {"README.md", "AGENTS.md", "MANUSCRIPT_STATUS.md"}
    section_like = {path.name for path in MANUSCRIPT.glob("[0-9][0-9]*.md")}
    assert section_like - configured == set()
    assert configured.isdisjoint(docs)
