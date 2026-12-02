# Paper Figures V4

Primary workspace: `ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur`.
Local commands use `scripts/remote.ps1` and the existing reverse proxy tunnel.

This module reads saved measured evidence and generates Fig. 7–30 only.
Fig. 1–6 are immutable references to V3. It never launches training, structural
inference, model export, or EnergyPlus. The old figure releases remain unchanged.

Reproduction on the server:

```bash
.venv_v2/bin/python scripts/paper_figures_v4/inspect_saved.py
.venv_v2/bin/python scripts/paper_figures_v4/prepare.py
.venv_v2/bin/python scripts/paper_figures_v4/review.py
.venv_v2/bin/python scripts/paper_figures_v4/build_all.py
.venv_v2/bin/python scripts/paper_figures_v4/auxiliary.py
.venv_v2/bin/python scripts/paper_figures_v4/qa_sheets.py
# Open the resulting images, resolve defects, and record actual reviewed hashes.
.venv_v2/bin/python scripts/paper_figures_v4/delivery.py --require-qa
```

The `extracted/` seed contains unchanged compact V3 extraction files, extended
with versioned V4 object and energy correspondence records. Full RDF/geometry,
IDF/SQL and hourly arrays remain on the server. The local mirror contains source,
configuration, exact briefs, compact metrics and identities, figures and reports.

`case_selection/review.json` records the scientific question, observed V3 issue,
eligible sources, original and selected cases, selection reason, complete cohort
context and limitations. Qualitative c44/c79 selection does not change a cohort.

`delivery_manifest.json` is the allowlist for Git and local transfer. Temporary
render logs, contact-review caches, Python bytecode and full raw data are excluded.
