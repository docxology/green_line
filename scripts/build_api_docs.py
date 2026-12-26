#!/usr/bin/env python3
"""Generate or verify docs/api/index.md from the package source (stdlib AST)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from green_line.api_docs import api_docs_current, write_api_docs  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args == ["--check"]:
        if api_docs_current():
            print("docs/api/index.md is current")
            return 0
        print(
            "docs/api/index.md is stale; run scripts/build_api_docs.py --write",
            file=sys.stderr,
        )
        return 1
    if args == ["--write"]:
        target = write_api_docs()
        print(f"wrote {target.relative_to(ROOT).as_posix()}")
        return 0
    print("usage: build_api_docs.py --write | --check", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
