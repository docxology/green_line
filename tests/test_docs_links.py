"""Documentation links resolve and the index covers every maintained page."""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DOCS = REPO / "docs"
LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def _targets(markdown: str) -> list[str]:
    values = []
    for raw in LINK.findall(markdown):
        target = raw.strip().split("#", 1)[0].strip()
        if not target or target.startswith(("http://", "https://", "mailto:")):
            continue
        values.append(target)
    return values


def test_docs_local_links_resolve_or_name_generated_figures():
    missing: list[str] = []
    for path in sorted(DOCS.rglob("*.md")):
        for target in _targets(path.read_text(encoding="utf-8")):
            resolved = (path.parent / target).resolve()
            if resolved.exists():
                continue
            generated = resolved.is_relative_to((REPO / "output").resolve())
            if not generated:
                missing.append(f"{path.relative_to(REPO)}: {target}")
    assert missing == []


def test_documentation_index_lists_every_docs_page_once():
    index = DOCS / "documentation-index.md"
    listed: list[Path] = []
    for target in _targets(index.read_text(encoding="utf-8")):
        resolved = (index.parent / target).resolve()
        assert resolved.is_file(), f"broken index link: {target}"
        listed.append(resolved)
    assert len(listed) == len(set(listed)), "duplicate documentation-index link"
    pages = {path.resolve() for path in DOCS.rglob("*.md")}
    missing = sorted(path.relative_to(DOCS).as_posix() for path in pages - set(listed))
    assert missing == []


def test_docs_do_not_retain_machine_local_paths():
    machine_path = re.compile(
        r"/Volumes/|/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/"
    )
    offenders = []
    for path in sorted(DOCS.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        if machine_path.search(text):
            offenders.append(str(path.relative_to(REPO)))
    assert offenders == []
