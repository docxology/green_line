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
    first_version = re.search(r"^## \[?\d.*$", changelog, re.MULTILINE)
    assert first_version and first_version.group() == f"## [{__version__}] (planned)"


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
    assert not re.search(r"^date-released:", citation, re.MULTILINE)
    assert config_date == "-".join(__version__.split(".")[:3])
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


def test_pyproject_uses_pep639_apache_license_and_setuptools_floor() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = pyproject["project"]
    assert project["license"] == "Apache-2.0"
    assert project["license-files"] == ["LICENSE"]
    requires = " ".join(pyproject["build-system"]["requires"])
    match = re.search(r"setuptools>=(\d+)", requires)
    assert match is not None and int(match.group(1)) >= 77


def test_codemeta_matches_repository_and_release_metadata() -> None:
    from green_line import __version__

    codemeta = json.loads((ROOT / "codemeta.json").read_text(encoding="utf-8"))
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    config = (ROOT / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8")
    assert "date-released:" not in citation.split("references:", 1)[0]
    config_date = re.search(r'^  date: "([^"]+)"', config, re.MULTILINE)
    assert config_date is not None
    assert codemeta["name"] == "green_line"
    assert codemeta["version"] == __version__
    assert codemeta["codeRepository"] == "https://github.com/docxology/green_line"
    assert codemeta["license"] == "https://spdx.org/licenses/Apache-2.0"
    assert "datePublished" not in codemeta
    assert codemeta["dateModified"] == config_date.group(1)
    assert "dateCreated" not in codemeta
    assert "Publication and citation guide" not in codemeta["description"]
    assert "Verified" not in codemeta["description"]
    assert "compliance-" not in json.dumps(codemeta).lower()


def test_citation_and_license_metadata_agree() -> None:
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    config = (ROOT / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8")
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert re.search(r"^license:\s*Apache-2\.0$", citation, re.MULTILINE)
    assert re.search(r'^  license: "Apache-2\.0"$', config, re.MULTILINE)
    assert 'repository-code: "https://github.com/docxology/green_line"' in citation
    assert "Apache License" in license_text and "Version 2.0" in license_text


def test_active_docs_and_metadata_do_not_use_compliance_names() -> None:
    active = (
        "README.md",
        "AGENTS.md",
        "CONTRIBUTING.md",
        "CITATION.cff",
        "pyproject.toml",
        "codemeta.json",
        ".zenodo.json",
        "compliance_profile.yaml",
        "docs/README.md",
        "docs/publication.md",
        "docs/verification.md",
        "docs/repository-standard.md",
        "docs/releases/v0.5.1.md",
        "docs/manuscript/README.md",
        "docs/manuscript/config.yaml",
    )
    offenders = [
        path
        for path in active
        if "compliance-" in (ROOT / path).read_text(encoding="utf-8").lower()
    ]
    assert offenders == []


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
