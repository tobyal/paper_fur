# Paper Figures V5

Display-only refinement of frozen V4 figures (parent `62429058661613dc6a003ce698f5eab7faf40ea1`). Run in the server workspace with `.venv_v2/bin/python`; use `scripts/remote.ps1` from Windows. No training, inference, export, bootstrap or EnergyPlus command is invoked.

1. Seed `results/paper_figures_v5/extracted` and `case_selection` from the corresponding V4 folders (copy; do not modify V4).
2. Run `prepare_v5.py` to record the parent guard and correct c44 / operation identities. It resolves actual saved RDF relationships and records the 12-building mechanism denominators.
3. Run `build_all.py` (or `--fig 17 18 ...`). Fig.22 and30 are copied byte-for-byte; all24 outputs retain PNG/PDF/SVG and independent panels.
4. Run `auxiliary_v5.py`. Only necessary auxiliary corrections are rendered; mature boards and old negative cases are hash-preserving copies/references.
5. Run `delivery.py` for tables, source maps, automated scientific checks and atlas. `table12.py` reads actual saved public failure records.
6. Run `qa_prepare.py`, actually inspect every main figure plus selected independent panels and auxiliary boards, fix issues, and record final source-image SHA256 and observations in `results/paper_figures_v5/visual_qa.json`. This step is intentionally not auto-passed.
7. Run `delivery.py --require-qa`, then `--manifest-only` after any report/code changes. The manifest is the selective Git/local delivery allowlist.

`inherited.py`, `baseline.py` and the rendering helpers retain source-backed geometry/statistical primitives. Active V5 design is in `specifications.py`. `reuse.py` records exact reused file hashes. `validation_v5.py` checks the required identity, floor-scale, A/T/R, IDF and reuse corrections in addition to prior scientific checks in `delivery.py`.

Whole-building annual crosswalk arrays are retained; display limits use only shown floors. Raw geometry, complete RDF, IDF/SQL and hourly simulation streams remain on the server. Historical c42/c37/c77 sources are archival evidence, not current Fig.17/18/25 display identities. Fig.1–6 continue to link to immutable V3 assets. All local geometric correspondence and reference overlays are post-hoc evaluation, not reconstruction inputs.
