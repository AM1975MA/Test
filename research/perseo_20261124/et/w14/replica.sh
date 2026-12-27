#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
sha256sum --quiet -c W14/archivi.sha256
a=../inputs/ETF
for n in 10 13;do unzip -oq "$a/Perseo_W$n.zip" "W$n/*";done
unzip -oq "$a/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz'
unzip -oq "$a/Perseo_F29_Ricerca.zip" -d orig
mkdir -p D2
(
cd D2
unzip -p "../$a/Perseo_ET173.zip" 'private/ETF/Perseo_Q_Ricerca_20261213.zip' > q.zip
unzip -oq q.zip
unzip -oq "../$a/Perseo_ET181.zip"
unzip -oq private/ETF/Perseo_ET12_ET14_Ricerca.zip 'et12/*'
unzip -oq "../$a/Perseo_ET182.zip" 'et182/*'
)
python W14/griglie.py
sha256sum --quiet -c W14/fonti.sha256
g++ -std=c++17 -O3 -fPIC -shared D2/et182/trail.cpp -o W14/trail.so
pids=()
for m in TR USA EU; do (python W14/test.py $m && python W14/coda.py $m) & pids+=($!);done
for pid in "${pids[@]}"; do wait "$pid";done
python W14/verifica.py
if test -f W14/esiti.sha256; then sha256sum --quiet -c W14/esiti.sha256;fi
