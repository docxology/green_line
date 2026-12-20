# releases

One packet per released version, all three files version-named:

- `vX.Y.Z.md` — the exact commands run and the measured results.
- `vX.Y.Z.audit.md` — findings from the independent read-only audit.
- `vX.Y.Z.validation.json` — machine-readable validation record.

`docs/publication.md` defines the authorized release and archive procedure. `tests/test_version_sync.py`
checks the package version against `pyproject.toml`, `CHANGELOG.md`,
`CITATION.cff`, `.zenodo.json`, and `docs/manuscript/config.yaml`, and checks
the Zenodo metadata license. Verify the DOI using the publication procedure.

## Reading the 0.2.0 evidence

The [release audit](v0.2.0.audit.md) reports the independent reviewer's
cross-runtime replay and visual inspection. The
[validation record](v0.2.0.validation.json) records the release gate and
artifact digests. The [October implementation record](../review_20261020.md)
summarizes the received review and records its body digest.

A later isolated rerun reproduced the baseline suite totals at the commit
named in the October record and the standalone suite totals at the commit
named in the release audit. The original received review, the reviewer's
48-report cross-runtime trace, and the visual inspection record were
unavailable for independent verification. Use the retained audit text for
those historical assertions and the validation record for the artifact
digests.
