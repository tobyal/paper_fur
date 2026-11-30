#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p third_party/v2 references/v2 logs/v2
while read -r name url revision; do
  if [ ! -d "third_party/v2/$name/.git" ]; then
    git clone --filter=blob:none --no-checkout "$url" "third_party/v2/$name"
    git -C "third_party/v2/$name" fetch --depth 1 origin "$revision"
    git -C "third_party/v2/$name" checkout --detach "$revision"
  fi
  test "$(git -C "third_party/v2/$name" rev-parse HEAD)" = "$revision"
done <<'REPOSITORIES'
CAGE https://github.com/ee-Liu/CAGE.git 11cf0d95686ec52526b3a20609c94abfb5fef602
PolyRoom https://github.com/3dv-casia/PolyRoom.git 5521f39c0d6def72ef53c7115580ceb664a739cd
ULTRA https://github.com/DeepGraphLearning/ULTRA.git 427966ad8ed60420eef034063d44f3153addff90
bim2sim https://github.com/BIM2SIM/bim2sim.git 270cd0a36fa9cd0181503702dcb50f8e7f4bbf39
REPOSITORIES
python3 -m venv .venv_v2
.venv_v2/bin/pip install -r requirements.txt pyshacl==0.30.1 scikit-image==0.25.2 scikit-learn==1.7.2 gdown==5.2.0 opencv-python-headless==4.11.0.86 Markdown==3.10
.venv_v2/bin/pip install -e third_party/moosas
.venv_v2/bin/pip freeze > references/v2/environment_geometry_lock.txt
python3 -m venv .venv_dl_v2
.venv_dl_v2/bin/pip install torch==2.1.0 torchvision==0.16.0 --index-url https://pypi.org/simple
.venv_dl_v2/bin/pip install numpy==1.26.4 scipy==1.15.3 shapely==2.1.2 pandas==2.3.3 matplotlib==3.10.9 opencv-python-headless==4.11.0.86 gdown==5.2.0 fvcore omegaconf==2.2.3 fairscale==0.4.6 timm==0.5.4 transformers==4.37.2 pycocotools tensorboard easydict pyyaml ninja scikit-image==0.25.2 einops
.venv_dl_v2/bin/pip install torch-scatter==2.1.2 torch-sparse==0.6.18 --only-binary=:all: -f https://data.pyg.org/whl/torch-2.1.0+cu121.html
.venv_dl_v2/bin/pip install torch-geometric==2.4.0
.venv_dl_v2/bin/pip install pygeos==0.14 rdflib==7.6.0 eppy==0.5.69
bash scripts/v2/bootstrap_mmdet.sh
.venv_v2/bin/python scripts/v2/acquire_weights.py
.venv_dl_v2/bin/pip freeze > references/v2/environment_learning_lock.txt
