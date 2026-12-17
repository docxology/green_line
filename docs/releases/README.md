# releases

One packet per released version, all three files version-named:

- `vX.Y.Z.md` — the exact commands run and the measured results.
- `vX.Y.Z.audit.md` — findings from the independent read-only audit.
- `vX.Y.Z.validation.json` — machine-readable validation record.

`docs/publication.md` defines the authorized release and archive procedure. `tests/test_version_sync.py`
checks the package version against `pyproject.toml`, `CHANGELOG.md`,
`CITATION.cff`, `.zenodo.json`, and `docs/manuscript/config.yaml`, and checks
the Zenodo metadata license. Verify the DOI using the publication procedure.
