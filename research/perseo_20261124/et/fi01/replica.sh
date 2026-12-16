#!/usr/bin/env bash
set -euo pipefail
export ETF="$(realpath "${1:?directory containing the two private input ZIPs}")"
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c inputs.sha256
(cd "$ETF" && sha256sum --quiet -c "$OLDPWD/private.sha256")
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared joint.cc -o joint.so
python frog.py form
python frog.py score
python peers.py form
python peers.py score
for m in USA EU TR; do python pairs.py "$m"; done
for m in USA EU TR; do python score.py "$m"; done
python score.py all
python direct.py form
python direct.py score
python verify.py
if [[ -f SHA256SUMS ]]; then sha256sum -c SHA256SUMS; fi
