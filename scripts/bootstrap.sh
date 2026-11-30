#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p third_party logs references
if [ ! -d third_party/moosas/.git ]; then
  git clone https://github.com/KLEGB/MOOSAS.git third_party/moosas
  git -C third_party/moosas checkout a933c6f84d421d2efcfe32ec4be6995c33034ffe
fi
test "$(git -C third_party/moosas rev-parse HEAD)" = a933c6f84d421d2efcfe32ec4be6995c33034ffe
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -e third_party/moosas
if [ ! -x third_party/energyplus/energyplus ]; then
  bash scripts/install_energyplus.sh
fi
python3 scripts/acquire.py
.venv/bin/pip freeze > references/environment-lock.txt
