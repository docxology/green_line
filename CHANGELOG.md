# Changelog

## [Unreleased]

## [2026.12.29] (planned)

### Changed

- Use calendar versions in the form `YYYY.MM.DD`, with an optional same-day revision. Earlier release identifiers remain unchanged.

## 0.5.1 — 2026-12-23

- Advance the evaluator version for the post-v0.5.0 `is_unicode_text` ASCII
  fast path, so this source tree has a distinct identity from the archived
  v0.5.0 source. Findings, report schemas, canonical encodings, and historical
  v0.5.0 artifacts are unchanged and retain their original evaluator pin.

## 0.5.0 — 2026-11-09

- Refuse declaration comparison when either reading is blocked by
  `INVALID_DESCRIPTION` or `INVALID_REGISTRY`, before envelope validation and
  marker subtraction. Blocked absence is not a declaration addition or removal.
- Preserve comparisons between scored readings, including `NEEDS_REWORK`, with
  existing subject, envelope correspondence, registry, policy, and chronology
  requirements. Comparison remains reported-surface subtraction, not a new
  common-applicability policy.
- Document both date-policy dimensions and the blocked-versus-scored boundary.
  Native statuses, schemas, canonical encodings, and historical artifacts retain
  their existing identities.

## 0.4.0 — 2026-11-08

- Reject foreign or missing native instrument context at the Green-only envelope
  producer in both ordinary and strict profiles. Custom native instruments still
  read and replay; Green custom registries and pointer-only matching remain valid.
- Classify unusable Unicode before normalized-input hashing. Retain deterministic
  rejected-text fingerprints without publishing protected description prose or
  code units; replay complete exclusions, diagnostics, context, and findings.
- Preserve strict UTF-8, valid non-ASCII canonical encodings, registry content,
  lexical screening, and metadata/date precedence. Reject unusable Unicode in
  instrument/vocabulary configuration and set aside malformed registry text.
- Advance the behavior release to 0.4.0 without relabeling historical artifacts.
  Distinguish Copper's allocation arithmetic and Iron's scenario-bound recorded
  recovery comparisons from Green's learner-owned marker coverage.

## 0.3.0 — 2026-11-06

- Emit figure registry 2.0 with canonical `alt_text`, including cover metadata.
  Preserve authored descriptions, historical figure registries, and native
  declaration, review, report, and transport identities.
- Document global lexical screening accurately; remove duplicate test-only
  observation intake paths while retaining the exported phrase/detection API,
  tag normalization, dated/undated parity, and STAGED noncertification boundary.
- Use American English in maintained registry, examples, figures, and prose.
  Registry text and worked-input changes require new content identities; retain
  historical 0.2.0 example bytes and producer pins rather than relabeling them.
- Separate current bundle generation from historical integrity/replay checks;
  document caller-supplied source provenance and a matching-checkout edition recipe.
- Align current support prose with Python >=3.11 and describe source availability
  without requiring public sibling access.
- Replace intake helper tests with public disposition/surface regressions and
  remove prose-copy gates; test registry-content identity changes behaviorally.
- Clarify that binding generation supplies metadata for Green's existing
  declaration; its working position remains the Line Set owner's assignment.
- Retain CLI rejection checks while removing incidental printed-count and
  bare-launch gates; refresh the genuine developer dependency lock.
- Require an explicit destination and producer SHA for envelope generation;
  a bare command can no longer overwrite the retained historical edition or
  silently label uncommitted source as HEAD.
- Include both required arguments in newly generated bundle invocation metadata;
  the recorded regeneration command must remain executable after the CLI cutover.
- Compute lexical exclusion once per normalized declaration without changing
  substring matching or date/metadata precedence.
- Keep historical 0.2.0 reports and envelopes byte-for-byte; current replay
  rejects their older evaluator identity, which requires its original producer.

## 0.2.0 — 2026-10-21

- Apply the same lexical exclusion to both observation channels; validate
  canonical registry fields, unique markers and declared vocabulary.
- Sort readings by record ID; archive replay context, normalized input
  identity, typed dispositions and marker evidence in native schema 2.0.
- Separate report matching, envelope validation and declared provenance;
  retain replayable native reports beside generated envelope examples.
- Add explicit scope/relevance, accurate formalism locations, stronger
  boundary and standalone-wheel tests, and generated worked-example prose.
- Add learner-owned next-review plans, explicit episode attribution/policy,
  and same-subject declaration comparisons without ranking or scores.
- Preserve the prior verified DOI pending Daniel's reserve-first Zenodo step.
- Independent release audit corrections: portable calendar-date grammar,
  refresh comparison with known dates, nonempty static scan gates, and
  synchronized bundle provenance documentation.

## 0.1.0 — 2026-08-29

- Initial release: registry (11 growth records, 6 families, 6 tags),
  fail-closed staged intake with counter-signal set-aside, staged evaluator,
  deterministic serialization and digests, report-envelope export, 3
  deterministic SVG figures, claim ledger, formalism ledger, manuscript,
  witness envelopes, and line_set binding declaration.
