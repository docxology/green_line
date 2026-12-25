"""Package version authority: pyproject and version.py agree."""

from __future__ import annotations

import tomllib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_pyproject_version_matches_package() -> None:
    from green_line import __version__

    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert pyproject["project"]["version"] == __version__


def test_citation_cff_version_matches() -> None:
    from green_line import __version__

    text = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    assert f"version: {__version__}" in text


def test_changelog_names_current_version() -> None:
    from green_line import __version__

    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert f"## {__version__}" in changelog


def test_uv_lock_project_version_matches_package() -> None:
    from green_line import __version__

    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    project = next(
        package for package in lock["package"] if package["name"] == "green-line"
    )
    assert project["version"] == __version__


def test_current_envelope_edition_paths_match_version() -> None:
    from green_line import __version__

    expected = f"current-envelopes/{__version__}"
    for relpath in (
        "data/envelopes/README.md",
        "docs/envelopes.md",
        "data/README.md",
    ):
        text = (ROOT / relpath).read_text(encoding="utf-8")
        assert expected in text, relpath


def test_publication_versions_and_license_agree():
    from green_line import __version__

    zenodo = json.loads((ROOT / ".zenodo.json").read_text())
    config = (ROOT / "docs" / "manuscript" / "config.yaml").read_text()
    assert zenodo["version"] == __version__
    assert f'version: "{__version__}"' in config
    assert "Apache-2.0" == zenodo["license"]
