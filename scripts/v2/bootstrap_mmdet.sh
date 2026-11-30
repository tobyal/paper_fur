#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
.venv_dl_v2/bin/pip install mmcv==2.1.0 --only-binary=:all: -f https://download.openmmlab.com/mmcv/dist/cu121/torch2.1/index.html
.venv_dl_v2/bin/pip install mmdet==3.3.0 mmengine==0.10.7
.venv_dl_v2/bin/pip install numpy==1.26.4 opencv-python==4.11.0.86
.venv_dl_v2/bin/pip freeze > references/v2/environment_learning_lock.txt
