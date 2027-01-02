"""Thin CLIs reject unintended launches without changing repository data."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def test_render_manuscript_rejects_unknown_format_before_writing(
    tmp_path: Path,
) -> None:
    output = tmp_path / "render"
    result = subprocess.run(
        [
            sys.executable,
            "scripts/render_manuscript.py",
            "--formats",
            "md,hmtl",
            "--output-dir",
            str(output),
        ],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"PYTHONPATH": str(ROOT / "src")},
    )
    assert result.returncode == 2
    assert "unknown output format(s): hmtl" in result.stderr
    assert not result.stdout
    assert not output.exists()


def test_build_figures_cli_rejects_arguments() -> None:
    result = subprocess.run(
        [sys.executable, "scripts/build_figures.py", "extra"],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"PYTHONPATH": str(ROOT / "src")},
    )
    assert result.returncode == 2


def test_gen_formalism_ledger_cli_rejects_arguments() -> None:
    result = subprocess.run(
        [sys.executable, "scripts/gen_formalism_ledger.py", "extra"],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"PYTHONPATH": str(ROOT / "src")},
    )
    assert result.returncode == 2


def test_gen_formalism_ledger_cli_check_mode(tmp_path: Path) -> None:
    check = subprocess.run(
        [sys.executable, str(ROOT / "scripts/gen_formalism_ledger.py"), "--check"],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"PYTHONPATH": str(ROOT / "src")},
    )
    assert check.returncode == 0, check.stdout + check.stderr
    assert "current" in check.stdout
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "green_formalism_check", ROOT / "scripts" / "gen_formalism_ledger.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    from green_line import formalism_ledger

    original = formalism_ledger.OUT
    try:
        formalism_ledger.OUT = tmp_path / "ledger.json"
        assert module.check_ledger() is False
        formalism_ledger.build_ledger()
        assert module.check_ledger() is True
    finally:
        formalism_ledger.OUT = original


def test_build_api_docs_cli_check_and_rejection() -> None:
    checked = subprocess.run(
        [sys.executable, "scripts/build_api_docs.py", "--check"],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"PYTHONPATH": str(ROOT / "src")},
    )
    assert checked.returncode == 0, checked.stdout + checked.stderr
    assert "current" in checked.stdout
    bad = subprocess.run(
        [sys.executable, "scripts/build_api_docs.py", "--unexpected"],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"PYTHONPATH": str(ROOT / "src")},
    )
    assert bad.returncode == 2
    assert "usage:" in bad.stderr
    assert not bad.stdout


def test_gen_binding_cli_rejects_arguments() -> None:
    result = subprocess.run(
        [sys.executable, "scripts/gen_binding.py", "extra"],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"PYTHONPATH": str(ROOT / "src")},
    )
    assert result.returncode == 2


def test_gen_binding_import_has_no_side_effects(tmp_path: Path) -> None:
    script = tmp_path / "scripts" / "gen_binding.py"
    script.parent.mkdir()
    script.write_text(
        (ROOT / "scripts" / "gen_binding.py").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (tmp_path / "data").mkdir()
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            f"import runpy; runpy.run_path({str(script)!r})",
        ],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        env={"PYTHONPATH": str(ROOT / "src")},
    )
    assert result.returncode == 0, result.stderr
    assert not (tmp_path / "data" / "binding_declaration.json").exists()


@pytest.mark.parametrize("missing", ("both", "output-dir", "source-commit"))
def test_gen_envelopes_requires_explicit_destination_and_producer(tmp_path, missing):
    destination = tmp_path / "edition"
    args = []
    if missing not in ("both", "output-dir"):
        args.extend(("--output-dir", str(destination)))
    if missing not in ("both", "source-commit"):
        args.extend(("--source-commit", "a" * 40))
    result = subprocess.run(
        [sys.executable, "scripts/gen_envelopes.py", *args],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    assert result.returncode == 2
    assert not destination.exists()
