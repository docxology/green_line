"""Prepared binding metadata for Green Line's existing Line Set declaration.

The Line Set owner assigns the working position. This declaration is neither an
instruction to append a duplicate Green Line nor authority to admit a color.
"""

from __future__ import annotations


def binding_declaration() -> dict[str, object]:
    """Return the owner-supplied metadata emitted by ``scripts/gen_binding.py``."""

    return {
        "id": "green_line",
        "color": "green",
        "question": "What is still growing?",
        "job": (
            "Capacity under development: apprenticeships, skills deliberately not "
            "yet mastered, with marker/counter-signal staging"
        ),
        "must_not_become": "A resume, a competence certification, or a virtue signal",
        "opus_stage": None,
        "working_position": None,
        "package_name": "green_line",
        "registry_noun": "growth records",
        "verdict_noun": "growth status",
    }
