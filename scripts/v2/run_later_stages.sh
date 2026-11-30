#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
while [ ! -f results/v2/historical_execution.json ] || [ ! -f results/v2/learning_benchmark_execution.json ]; do sleep 20; done
nice -n 10 .venv_v2/bin/python scripts/v2/run_matrix.py --manifest configs/v2/raw_m3_benchmark.json --workers 6 --resume > logs/v2/raw_m3.log 2>&1
nice -n 10 .venv_v2/bin/python scripts/v2/run_legacy_energy.py > logs/v2/legacy_energy.log 2>&1
