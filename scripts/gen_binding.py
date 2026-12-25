#!/usr/bin/env python3
"""Emit owner-supplied metadata for Green Line's existing declaration."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from green_line.binding import binding_declaration

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    if len(sys.argv) != 1:
        print("usage: gen_binding.py (no arguments)", file=sys.stderr)
        return 2
    out = ROOT / "data" / "binding_declaration.json"
    out.write_text(json.dumps(binding_declaration(), indent=2) + "\n", encoding="utf-8")
    print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
