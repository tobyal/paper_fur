#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
name=EnergyPlus-23.1.0-87ed9199d4-Linux-Ubuntu22.04-x86_64.tar.gz
base=https://github.com/NatLabRockies/EnergyPlus/releases/download/v23.1.0
mkdir -p third_party/downloads third_party/energyplus
curl -fL --retry 3 "$base/$name" -o "third_party/downloads/$name"
curl -fL --retry 3 "$base/sha256sums.txt" -o third_party/downloads/energyplus-sha256sums.txt
cd third_party/downloads
grep "$name" energyplus-sha256sums.txt | sha256sum -c -
tar -xzf "$name" -C ../energyplus --strip-components=1
../energyplus/energyplus --version
