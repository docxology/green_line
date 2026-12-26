"""Release notes exist, match CHANGELOG versions, and link to local files."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RELEASES = ROOT / "docs" / "releases"
NOTE_HEADING = re.compile(
    r"^# (?:Release packet — Green Line (\d+\.\d+\.\d+) \((\d{4}-\d{2}-\d{2})\)"
    r"|Green Line v(\d+\.\d+\.\d+) release note — (\d{4}-\d{2}-\d{2}))$"
)
LOCAL_LINK = re.compile(r"\]\(([^)]+)\)")


def _local_links(markdown: str) -> list[str]:
    return [
        target
        for target in LOCAL_LINK.findall(markdown)
        if not target.startswith(("http://", "https://", "#"))
    ]


def test_release_notes_match_changelog_versions_and_index() -> None:
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    entries = dict(
        re.findall(
            r"^## (\d+\.\d+\.\d+) — (\d{4}-\d{2}-\d{2})$",
            changelog,
            re.MULTILINE,
        )
    )
    assert entries
    index = (RELEASES / "README.md").read_text(encoding="utf-8")
    for version, date in entries.items():
        if tuple(map(int, version.split("."))) < (0, 2, 0):
            continue
        note_path = RELEASES / f"v{version}.md"
        assert note_path.is_file(), f"missing release note for {version}"
        first_line = note_path.read_text(encoding="utf-8").splitlines()[0]
        match = NOTE_HEADING.fullmatch(first_line)
        assert match, f"unexpected release heading: {first_line}"
        assert tuple(group for group in match.groups() if group) == (version, date)
        assert f"(v{version}.md)" in index, f"release note {version} is not indexed"


def test_release_index_and_notes_local_links_resolve() -> None:
    index_path = RELEASES / "README.md"
    index = index_path.read_text(encoding="utf-8")
    assert "## Reading the 0.2.0 evidence" in index
    assert _local_links(index)
    paths = [index_path]
    for version in ("0.3.0", "0.4.0", "0.5.0", "0.5.1"):
        paths.append(RELEASES / f"v{version}.md")
    for path in paths:
        markdown = path.read_text(encoding="utf-8")
        for target in _local_links(markdown):
            link_path = (path.parent / target.split("#", 1)[0]).resolve()
            assert link_path.is_file(), f"unresolved link in {path.name}: {target}"
