# Green Line interfaces

Import the supported names from `green_line`. The runtime uses the standard
library and evaluates the declarations supplied by the caller in memory.
The package declares no installed console command or service endpoint.

The complete generated reference — every public export with its defining
module and signature, every runtime module, and the script entry points — is
in the [API reference index](index.md). It is generated from the package source
with the standard-library AST by
[`scripts/build_api_docs.py`](../../scripts/build_api_docs.py)
(`--write` / `--check`); do not edit it by hand.

| Surface | Input and result | Source and guide |
| --- | --- | --- |
| Read declarations | `read_cultivation` accepts a `CultivationAttempt` and returns a `GreenReading`. `read_with_surfaces` also returns the typed marker surfaces aligned with the findings. Pin `as_of` and the observation-age policy for repeatable review. | [Evaluator](../../src/green_line/evaluator.py) · [Run a reading](../development.md#run-a-reading) |
| Set the evaluation scope | `GreenRecord`, `GrowthKind`, `GrowthStatus`, `SignalStatus`, `RecordFinding`, `MarkerSurfaces`, and `Observation` describe the typed inputs and results. `GREEN_RECORDS`, `TAG_VOCABULARY`, and `registry_ids` expose the bundled registry. `COUNTER_SIGNAL_PHRASES` and `is_counter_signal` expose its lexical screening rule. | [Data model](../../src/green_line/model.py) · [Registry](../../src/green_line/registry.py) · [Intake](../../src/green_line/intake.py) |
| Serialize and replay | `canonical_reading`, `canonical_registry`, `reading_digest`, and `registry_digest` expose native bytes as text or digests. `replay_reading` verifies a native report against the pinned context. Unsupported schemas or evaluator identities are refused. | [Serialization](../../src/green_line/serialization.py) · [Native reports](../native_reports.md) |
| Export and bind a reading | `ReadingEnvelope`, `reading_envelope`, `canonical_envelope`, `validate_envelope`, `report_matches`, `envelope_matches_reading`, and `provenance_digest` expose envelope construction and verification. The associated constants are `ENVELOPE_SCHEMA`, `GREEN_LINE_ID`, and `SCOPE_AND_NONCLAIMS`. | [Envelope implementation](../../src/green_line/envelope.py) · [Envelope checks](../envelopes.md) |
| Compare declared markers | `compare_readings` takes two readings and their envelopes. It requires matching subject, registry and policy and chronological review dates. `DeclarationComparison` records marker additions, removals, refreshes and remaining gaps. `EvaluationContext`, `IntakeDisposition`, `MarkerEvidence`, and `NextReview` carry structured review details. | [Comparison](../../src/green_line/comparison.py) · [Review records](../practice_records.md) |

`__version__` identifies the installed evaluator version. The
[package initializer](../../src/green_line/__init__.py) lists the public
exports. The [project scripts](../../scripts/README.md) are local maintenance
entry points. Figure and envelope generation can write to their documented
output locations. The [claim boundaries](../claim_boundaries.md) apply to all
readings and comparisons.

[Documentation index](../README.md) · [Complete API reference](index.md)
