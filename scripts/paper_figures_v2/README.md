# Paper Figures V2

This is a read-only renderer for the existing frozen study, based on V1 commit `d909132c5c9d25c7f37c2208c1c4fe1c486b4d04`. It does not train models, run reconstruction inference, change objective parameters or invoke EnergyPlus. Forty retained groups keep their original IDs; twelve retired independent groups are transferred to compact tables, retained groups or the untouched V1 archive.

Run on `ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur`, where the saved experiment geometry, RDF, IDF and SQL files exist. The Git delivery deliberately omits those large raw inputs. Consequently a fresh Git clone alone can view every delivered figure and compact plot specification, but cannot regenerate raw-geometry figures without the server artifacts. Each figure JSON records the exact required source paths and SHA256 values.

```powershell
.\scripts\remote.ps1 -Command '.venv_v2/bin/python scripts/paper_figures_v2/build_all.py --check'
.\scripts\remote.ps1 -Command '.venv_v2/bin/python scripts/paper_figures_v2/build_all.py'
.\scripts\remote.ps1 -Command '.venv_v2/bin/python scripts/paper_figures_v2/delivery.py tables'
.\scripts\remote.ps1 -Command '.venv_v2/bin/python scripts/paper_figures_v2/delivery.py auxiliary'
.\scripts\remote.ps1 -Command '.venv_v2/bin/python scripts/paper_figures_v2/delivery.py atlas'
```

For a subset use `build_all.py --figures R03 K02 E04`. `--check` constructs specifications without rendering or running research experiments. All output writes stay within V2 directories. The wrapper preserves the existing reverse-proxy setup and clears new forwards.

After **actually opening the generated images**, update `results/paper_figures_v2/visual_qa.json` with observed issues and inspected high-resolution panel paths; then run `delivery.py validate`, `delivery.py report` and `delivery.py manifest`, in that order. A stored visual-review record is evidence of that review, not permission to claim that newly modified outputs were re-inspected. Validation checks the V1 delivery manifest, three existing frozen-asset manifests, all displayed RDF neighborhoods, output files, source checksums and the required review coverage. The final manifest is a file allowlist for selective Git/local delivery; it excludes caches, render drafts and QA thumbnails.

The implementation uses Matplotlib, Shapely constrained triangulation, NetworkX layout selection and Graphviz `dot`. Versions and display tolerances are in `configs/paper_figures_v2/protocol.json`. No random samples are generated for rendering. Geometry sectioning, floor offsets and local crops affect display only; original coordinates are retained. Physical wall bases, rather than window-sill heights, define displayed storeys. 2D/statistical panels and standalone Graphviz PDFs/SVGs contain vector elements; 3D layers and graph previews inside compound review boards are rasterized at 300 dpi. Large boards are for inspection; independent panels should be used for publication composition.

Primary entry points are `geometry_figures.py`, `quantitative.py`, `knowledge_figures.py`, `energy_figures.py` and `other_figures.py`. `captions.py` and `quality_notes.py` define the final captions and scope limitations. `delivery.py` builds tables, the HTML atlas, contact sheets, revision report and checksum manifest. The atlas can be opened as a local file at `figures/paper_v2/index.html`; no publishing service is required.
