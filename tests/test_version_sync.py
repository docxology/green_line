"""Package version authority: pyproject and version.py agree."""

from __future__ import annotations

import tomllib
import datetime
import json
import re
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


def test_current_envelope_edition_is_not_claimed_before_generation() -> None:
    from green_line import __version__

    expected = f"current-envelopes/{__version__}"
    for relpath in (
        "data/envelopes/README.md",
        "docs/envelopes.md",
        "data/README.md",
    ):
        text = (ROOT / relpath).read_text(encoding="utf-8")
        assert expected not in text, relpath
    assert not (ROOT / "data" / "current-envelopes").exists()


def test_publication_versions_and_license_agree():
    from green_line import __version__

    zenodo = json.loads((ROOT / ".zenodo.json").read_text())
    config = (ROOT / "docs" / "manuscript" / "config.yaml").read_text()
    assert zenodo["version"] == __version__
    assert f'version: "{__version__}"' in config
    assert "Apache-2.0" == zenodo["license"]


def test_publication_dates_and_current_edition_agree() -> None:
    from green_line import __version__

    config = (ROOT / "docs" / "manuscript" / "config.yaml").read_text()
    version_match = re.search(r'^  version: "([^"]+)"', config, re.MULTILINE)
    date_match = re.search(r'^  date: "([^"]+)"', config, re.MULTILINE)
    assert version_match and date_match
    assert version_match.group(1) == __version__
    config_date = date_match.group(1)
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    released_match = re.search(r'^date-released: "([^"]+)"', citation, re.MULTILINE)
    assert released_match and released_match.group(1) == config_date
    parsed = datetime.date.fromisoformat(config_date)
    formatted = f"{parsed.strftime('%B')} {parsed.day}, {parsed.year}"
    publication = (ROOT / "docs" / "publication.md").read_text(encoding="utf-8")
    assert f"Source edition **{__version__}**, dated {formatted}." in publication


def test_manuscript_config_includes_template_metadata_fields() -> None:
    config = (ROOT / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8")
    assert (ROOT / "docs" / "manuscript").is_dir()
    assert re.search(r'^manuscript_dir: "docs/manuscript"$', config, re.MULTILINE)
    assert re.search(
        r'^  github_repository: "docxology/green_line"$', config, re.MULTILINE
    )
    assert re.search(r'^  release_status: "unreleased"$', config, re.MULTILINE)


def test_verified_archive_dois_are_synchronized() -> None:
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    zenodo = json.loads((ROOT / ".zenodo.json").read_text())
    config = (ROOT / "docs" / "manuscript" / "config.yaml").read_text()
    publication = (ROOT / "docs" / "publication.md").read_text(encoding="utf-8")
    related = {entry["identifier"]: entry for entry in zenodo["related_identifiers"]}
    for doi in (
        "10.5281/zenodo.24124419",
        "10.5281/zenodo.24069457",
        "10.5281/zenodo.22833492",
    ):
        assert doi in citation
        assert doi in zenodo["notes"]
        assert related[doi]["scheme"] == "doi"
    assert 'archived_version_doi: "10.5281/zenodo.24124419"' in config
    assert "10.5281/zenodo.24124419" in publication
