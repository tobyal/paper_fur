# Paper Figures V3

This is a plotting and evidence-audit release. It does not run reconstruction, training, parameter selection or EnergyPlus. V1/V2 figure assets and frozen research modules remain unchanged.

The primary workspace is `ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur`. From the Windows delivery mirror use `scripts/remote.ps1 -Command '<command>'`; the wrapper supplies the existing proxy and headless plotting environment. Do not create another reverse SSH forward.

Reproduction requires the saved server evidence; raw geometry, RDF, IDF, SQL and hourly arrays are deliberately excluded from Git delivery.

```sh
.venv_v2/bin/python scripts/paper_figures_v3/extract_evidence.py
.venv_v2/bin/python scripts/paper_figures_v3/additional_audits.py
.venv_v2/bin/python scripts/paper_figures_v3/build_all.py
.venv_v2/bin/python scripts/paper_figures_v3/auxiliary.py
.venv_v2/bin/python scripts/paper_figures_v3/delivery.py
```

Generate any individual manuscript figure with `build_all.py --fig 9`, or several with `--fig 9 15 16`. `--check` resolves specifications without rendering. `auxiliary.py --group queries` selects a supplementary group. The delivery script generates the atlas, six reports and integrity checks.

After actually inspecting all thirty main PNGs and critical independent panels, record the inspected output hashes in `results/paper_figures_v3/visual_qa.json`. Then run `delivery.py --require-qa`. A regenerated file invalidates the old visual-review hash; automated checks do not replace actual inspection.

`configs/paper_figures_v3/render_protocol.json` records exact source-document hashes, environment versions, rendering dimensions and scope. `results/paper_figures_v3/plot_data/` retains saved panel values, original source paths/hashes, actual URI/geometry references and display-only space correspondence. `extracted/` adds full source-coverage, common-pool, equivalence, geometry-identity, demand-crosswalk and repaired-window audits.

The frozen experiment measurements are authoritative. Simplified method diagrams are explanatory schematics. A/B/C mean actual decision evidence, post-hoc checks and engineering dependencies; the figures never reinterpret later checks as original inference inputs.
