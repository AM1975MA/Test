#!/bin/bash
# Dalla directory che contiene W18. Replica W18B da pannelli nuovi, senza archivio storico.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
a=$(mktemp -d)
trap 'rm -rf -- "$a"' EXIT
cp -r W18/privato/dipendenze/. "$a/"
mkdir -p "$a/W18/privato" "$a/D2/tmp"
cp W18/{motore,solo}.py "$a/W18/"
cp W18/privato/famiglie_TR.csv "$a/W18/privato/"
python - "$a" <<'PY'
import sys,numpy as np
from pathlib import Path
for m in ('TR','USA','EU'):
 p=Path('W18/privato')/(m+'_mercato.npz')
 with np.load(p) as d:np.savez(Path(sys.argv[1])/p,**{k:d[k] for k in ('names','dates','daily')})
PY
grep ' W18/solo_.*csv$' W18/esiti.sha256 > "$a/check.sha256"
cd "$a"
g++ -std=c++17 -O3 -fPIC -shared D2/et182/trail.cpp -o D2/tmp/trail.so
python W18/solo.py
sha256sum -c check.sha256
