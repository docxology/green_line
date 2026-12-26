# Manuscript rendering

Manuscript sources live in `docs/manuscript/`:

- `config.yaml` — paper metadata (`paper.title`, `paper.version`, `authors`, `files`)
- `references.bib` — bibliography
- ordered `00_abstract.md` through `06_conclusion.md` and `99_references.md`
  — the eight authored sections listed in `files`
- `figures/` — figure directory notes

Tests check that every file listed in `files` exists, is non-empty, and has no
unresolved placeholders (`{{token}}` or `<<TOKEN>>`), and that the list matches
the eight sections in the [manuscript index](../manuscript/README.md). Rendering
uses the pinned Template workflow in the
[development guide](../development.md#render-and-validate-the-manuscript);
build the cover with `scripts/build_figures.py` first. Generated outputs stay
under `output/`.
