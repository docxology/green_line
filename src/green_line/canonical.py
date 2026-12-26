"""Canonical registry serialization shared by evaluation and reports."""

from __future__ import annotations

import hashlib
import json

from .model import GreenRecord


def canonical_registry(records: tuple[GreenRecord, ...]) -> str:
    """Serialize records into stable JSON for review and comparison."""

    payload = [
        record.canonical() for record in sorted(records, key=lambda item: item.id)
    ]
    return json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )


def registry_digest(records: tuple[GreenRecord, ...]) -> str:
    """Return a SHA-256 digest of the canonical registry serialization."""

    return hashlib.sha256(canonical_registry(records).encode("utf-8")).hexdigest()
