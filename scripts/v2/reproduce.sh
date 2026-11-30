#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
# Prerequisite: V1 bootstrap + prepare.py have produced immutable input data.
test -f data/corrupted/manifest.json
test -x .venv_v2/bin/python
.venv_v2/bin/python -m pytest tests -q
.venv_v2/bin/python scripts/v2/integration_checks.py
.venv_v2/bin/python scripts/v2/run_matrix.py --phase development --workers 8 --resume
.venv_v2/bin/python scripts/v2/freeze_and_plan.py
.venv_v2/bin/python scripts/v2/plan_equal_input_m3.py
.venv_v2/bin/python scripts/v2/run_matrix.py --phase historical --workers 8 --resume
.venv_v2/bin/python scripts/v2/run_matrix.py --manifest configs/v2/learning_benchmark.json --workers 2 --timeout 900 --resume
.venv_v2/bin/python scripts/v2/run_matrix.py --manifest configs/v2/raw_m3_benchmark.json --workers 8 --resume
.venv_v2/bin/python scripts/v2/boundary_transform_benchmark.py
.venv_v2/bin/python scripts/v2/native_export_batch.py
.venv_v2/bin/python scripts/v2/knowledge_dataset.py
.venv_v2/bin/python scripts/v2/refresh_knowledge_validation.py
.venv_v2/bin/python scripts/v2/knowledge_baselines.py
.venv_v2/bin/python scripts/v2/geometric_relation_validation.py
CUDA_VISIBLE_DEVICES=1 CUDA_HOME=/usr/local/cuda-12.4 MAX_JOBS=2 .venv_dl_v2/bin/python scripts/v2/ultra_inference.py
.venv_dl_v2/bin/python scripts/v2/legacy_batch.py
.venv_v2/bin/python scripts/v2/run_legacy_energy.py
.venv_v2/bin/python scripts/v2/ifc_compatibility.py
.venv_v2/bin/python scripts/v2/run_full_energy.py
.venv_v2/bin/python scripts/v2/capture_provenance.py
.venv_v2/bin/python scripts/v2/build_registry.py
.venv_v2/bin/python scripts/v2/failure_index.py
.venv_v2/bin/python scripts/v2/summarize.py --final
.venv_v2/bin/python scripts/v2/figures.py
.venv_v2/bin/python scripts/v2/report.py
.venv_v2/bin/python scripts/v2/audit.py
