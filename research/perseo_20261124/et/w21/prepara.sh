#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A=$(realpath "$1")
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W21/input.sha256")
for k in W16 W17 W19 W20;do unzip -qo "$A/Perseo_$k.zip" "$k/*";done
sha256sum --quiet -c W19/privati.sha256
sha256sum --quiet -c W20/privato/matrici.sha256
sha256sum --quiet -c W20/esiti.sha256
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
python W21/estrai.py
