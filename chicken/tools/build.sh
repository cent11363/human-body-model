#!/bin/sh
# 鶏の形をプログラムで作り、../data/*.json に書き出す(gcc、Python 3、Node.js が必要)
set -e
cd "$(dirname "$0")"
gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC sdf.c -o sdf.so -lm
[ -d node_modules ] || npm install
python3 make.py
python3 feathers.py
python3 pack.py
node enc.mjs
