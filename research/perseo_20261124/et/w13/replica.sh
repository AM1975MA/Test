#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p check13
sha256sum --quiet -c W12/fonti.sha256
sha256sum --quiet -c W13/fonti.sha256
g++ -O3 -std=c++17 -fPIC -shared D2/et182/trail.cpp -o W13/trail.so
python W13/costruisci.py
python W13/rigenera.py
python W13/tagli.py
# I controlli delle origini si eseguono separatamente con origini.sh
python W13/calibra.py &
p=$!
for variant in '' '--liquido'; do
 pids=()
 for m in TR USA EU; do python W13/prova.py "$m" $variant & pids+=("$!"); done
 for pid in "${pids[@]}"; do wait "$pid"; done
done
wait "$p"
python W13/statistiche.py
python W13/verifica.py
python W13/diagnosi.py
if test -f W13/esiti.sha256; then sha256sum --quiet -c W13/esiti.sha256; fi
