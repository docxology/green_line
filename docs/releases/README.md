# releases

The local evidence packet in this directory is for **v0.2.0**. For later
source deposits, see [Verified deposits](#verified-deposits). Use these
filenames when recording another release packet:

- `vX.Y.Z.md` — the exact commands run and the measured results.
- `vX.Y.Z.audit.md` — findings from the independent read-only audit.
- `vX.Y.Z.validation.json` — machine-readable validation record.

`docs/publication.md` defines the authorized release and archive procedure. `tests/test_version_sync.py`
checks the package version against `pyproject.toml`, `CHANGELOG.md`,
`CITATION.cff`, `.zenodo.json`, and `docs/manuscript/config.yaml`, and checks
the Zenodo metadata license. Verify the DOI using the publication procedure.

## Verified deposits

For **v0.5.0**, see the [tagged source](https://github.com/docxology/green_line/tree/v0.5.0)
and [verified source ZIP](https://doi.org/10.5281/zenodo.24124419). The
[publication guide](../publication.md) identifies the separate v0.4.0
source ZIP and v0.1.0 working paper.

## Reading the 0.2.0 evidence

Read the [release packet](v0.2.0.md) for the release team's commands and
measured results, the [release audit](v0.2.0.audit.md) for the independent
reviewer's cross-runtime and visual observations, and the
[October implementation record](../review_20261020.md) for the received
review summary and body digest.

The [validation record](v0.2.0.validation.json) separates test results and
coverage from the `source_commit`, `engine_commit`, and named artifact
digests. Its `cross_runtime_replay` entries are aggregate counters for
Python 3.14-to-3.10 replay, identical Python 3.10/3.14 outputs, and Python
3.10 installed-wheel cases. The record supplies no per-case list or map
to the reviewer's 48-report trace.

A later isolated rerun reproduced the baseline suite totals at the commit
named in the October record and the standalone suite totals at the commit
named in the release audit. The original received review, the reviewer's
48-report cross-runtime trace, and the visual inspection record were
unavailable for independent verification. Use the retained audit text for
those historical assertions and the validation record for the artifact
digests.
