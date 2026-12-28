#!/bin/sh
# BodyParts3D から ../data/*.json を作り直す
set -e
cd "$(dirname "$0")"
mkdir -p work
[ -d work/bp3d ] || git clone --depth 1 https://github.com/Kevin-Mattheus-Moerman/BodyParts3D work/bp3d
[ -d node_modules ] || npm install
python3 scan.py > work/scan.txt
python3 build.py
python3 schem.py
python3 pack.py
node enc.mjs
