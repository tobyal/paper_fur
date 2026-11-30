#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
.venv/bin/python scripts/inspect_data.py
.venv/bin/python scripts/prepare.py
.venv/bin/python scripts/export_obj.py
.venv/bin/python -m pytest tests -q
nice -n 10 .venv/bin/python scripts/run_experiments.py --workers 12
nice -n 10 .venv/bin/python scripts/run_energy.py --workers 6
.venv/bin/python scripts/normalize_cache_provenance.py
.venv/bin/python scripts/capture_environment.py
.venv/bin/python scripts/export_graph_examples.py
.venv/bin/python scripts/summarize.py
.venv/bin/python scripts/figures.py
.venv/bin/python scripts/report.py
.venv/bin/python scripts/audit.py
