# AGENTS.md — `green_line/scripts`

## Script contract

Every file in `scripts/` is a thin CLI over `src/`. Business logic belongs in
`src/green_line/`, not here. Scripts bootstrap `src/` onto `sys.path`, reject
unexpected arguments, and delegate to one package entrypoint.

## Files

- `build_api_docs.py` — writes or checks the generated `docs/api/index.md` reference (`--write` / `--check`) via `green_line.api_docs`
- `build_figures.py` — calls `green_line.figures.build_figures()` and prints the figure count
- `gen_binding.py` — writes `data/binding_declaration.json`
- `gen_envelopes.py` — generates a new edition through the public API; requires an explicit destination and producer SHA rather than overwrite historical `data/envelopes/` by default
- `gen_formalism_ledger.py` — regenerates `data/formalism_claim_ledger.json` via `green_line.formalism_ledger.build_ledger()` (`--check` verifies without writing)

## Canonical commands

```bash
uv run pytest tests/
uv run python scripts/gen_formalism_ledger.py
uv run python scripts/gen_binding.py
uv run python scripts/gen_envelopes.py --output-dir output/example-bundles/<actual-producer-sha> --source-commit <actual-producer-sha>
uv run python scripts/build_figures.py
```
