#!/bin/bash
# Dalla radice contenente W16, argomento = directory dei nove ZIP della Library più ET184.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A=$(realpath "$1")
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W16/archivi.sha256")
mkdir -p D2/{tmp,inputs} rebuild/senza
for k in W09 W10 W11 W13;do unzip -qo "$A/Perseo_$k.zip" "$k/*";done
unzip -qo "$A/Perseo_F29_Ricerca.zip" -d D2/inputs
unzip -qo "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz'
unzip -qo "$A/Perseo_ET173.zip" 'et119/*' 'private/ETF/Perseo_Q*' -d D2
unzip -qo "$A/Perseo_ET181.zip" -d D2
unzip -qo "$A/Perseo_ET182.zip" 'et182/*' -d D2
unzip -qo "$A/Perseo_ET184.zip" 'et184/out/*.json' -d D2
(cd D2
 unzip -qo private/ETF/*Q_Ricerca* 'prova/*'
 unzip -qo private/ETF/*ET12* 'et12/*'
 g++ -O3 -ffp-contract=off -std=c++17 -fPIC -shared et182/trail.cpp -o tmp/trail.so
 for m in TR USA EU; do ln -sf ../../rebuild/senza/grid_${m}d2.npz tmp/prices_$m.npz; done)
sha256sum --quiet -c W11/esiti.sha256
python W16/fit.py
python W16/griglie.py
sha256sum --quiet -c W11/fonti.sha256
grep -E 'trail.cpp|corrette/|W10/pesi.py|W10/conto.py|W10/.*_fit.csv' W13/fonti.sha256 | sha256sum --quiet -c -
python W16/replica.py &
pid=$!
python W16/nomi.py
wait "$pid"
pids=()
for m in TR USA EU; do python W16/confronto.py "$m" & pids+=("$!"); done
for pid in "${pids[@]}";do wait "$pid";done
python W16/statistiche.py
python W16/verifica.py
sha256sum -c W16/esiti.sha256
