#!/usr/bin/env python3
"""Regenerate ``data/formalism_claim_ledger.json`` from the manuscript blocks.

Thin orchestrator: parsing and derivation live in
``green_line.formalism_ledger``; this file only guards the invocation.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from green_line.formalism_ledger import build_ledger, check_ledger


def main() -> int:
    args = sys.argv[1:]
    if args == ["--check"]:
        if check_ledger():
            print("data/formalism_claim_ledger.json is current")
            return 0
        print(
            "data/formalism_claim_ledger.json is stale; "
            "run scripts/gen_formalism_ledger.py",
            file=sys.stderr,
        )
        return 1
    if args:
        print(
            "usage: gen_formalism_ledger.py [--check]",
            file=sys.stderr,
        )
        return 2
    print(build_ledger())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
