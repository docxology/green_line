# Verification — green_line

Run these checks from a clean checkout after `uv sync --locked`, with
`rsvg-convert` installed on `PATH` (the figure builder and cover tests
require it).

```bash
uv run --no-sync pytest tests/ --cov=src --cov-report=term
uv run --no-sync ruff check src tests scripts
uv run --no-sync ruff format --check src tests scripts
uvx --from basedpyright==1.40.2 basedpyright src/green_line --level error
uv lock --check
uv run --no-sync python scripts/build_api_docs.py --check
uv run --no-sync python scripts/gen_formalism_ledger.py --check
uv run --no-sync python scripts/build_figures.py
```

| Surface | Verified by |
| --- | --- |
| Tests | `uv run --no-sync pytest tests/ --cov=src --cov-report=term` enforces the configured coverage floor |
| Lint and formatting | `ruff check` and `ruff format --check` over `src tests scripts` |
| Types | `basedpyright src/green_line --level error`; CI gates zero errors while surfacing advisory warnings |
| Lockfile | `uv lock --check` |
| API reference | `scripts/build_api_docs.py --check` and `tests/test_api_docs.py` verify the generated `docs/api/index.md` covers every public export, module, and script entry point |
| Version and metadata | `tests/test_version_sync.py` checks package, pyproject, CITATION, CodeMeta, license, and release-date parity |
| Manuscript sources | `tests/test_manuscript_config.py` checks that `config.yaml` lists exactly the eight authored sections, each exists, is non-empty, and has no unresolved placeholder; `tests/test_formalism_claim_ledger.py` binds the formalism labels. Full rendering uses the pinned Template procedure in [development.md](development.md#render-and-validate-the-manuscript), which is not part of the clean-checkout unit run |
| Documentation | `tests/test_docs_links.py` checks that local links resolve, that the documentation index lists every maintained docs page once, and that generated `output/figures/` targets are explicit |
| Derived artifacts | `scripts/gen_formalism_ledger.py --check`, `tests/test_formalism_claim_ledger.py`, `tests/test_binding_declaration.py`, and `tests/test_worked_example.py` |
| Figures | `tests/test_figures.py` checks deterministic SVG/PNG builds and that the built registry's `cover` entry carries the same hashes as its `figures` entry; `scripts/build_figures.py` generates `output/figures/` |

## Expected results

Tests pass and the repository satisfies the required checks of
`docs/repository-standard.md`. Generated figure outputs belong under the
git-ignored `output/figures/` directory; run `scripts/build_figures.py` before
rendering or inspecting the manuscript. Record the exact output when changing
results, figures, or manuscript claims.
