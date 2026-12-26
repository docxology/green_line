# AGENTS.md — Green Line interface documentation

Follow the [documentation guide](../AGENTS.md). `docs/api/index.md` is generated
from the package source by `scripts/build_api_docs.py` (standard-library AST);
regenerate with `--write` and verify with `--check` after changing exports,
public signatures, module docstrings, or script entry points. Never hand-edit
the generated index.

Check the [export list](../../src/green_line/__init__.py) and the implementation
before changing package claims. Keep the evaluator, native report, and envelope
contracts distinct. Retain the [claim boundaries](../claim_boundaries.md).
