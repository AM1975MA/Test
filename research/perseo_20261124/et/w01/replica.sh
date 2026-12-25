#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
# Eseguire dalla directory contenente W01, in una cartella nuova.
if [[ "${1:-}" == "completa" ]]; then
 src="${2:?secondo argomento cartella assoluta con gli ZIP sorgente}"
 unzip -q "$src/Perseo_EQ12.zip" -d hist
 unzip -qo "$src/Perseo_EQ13T.zip" -d hist
 unzip -qo "$src/Perseo_ET206.zip" 'priv/*'
 unzip -qo "$src/Perseo_ET206_LEAN.zip" 'results206/lean/*'
 unzip -qo "$src/Perseo_ET207.zip" 'et207/*'
 unzip -qo "$src/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz'
 (cd hist; for t in A C;do cp esecuzione/$t/date* tmp12/$t/;done; python eq13/prepara.py)
 g++ -O3 -ffp-contract=off -fPIC -shared -std=c++17 et207/conto.cpp -o et207/conto.so
 python W01/conti.py
fi
python W01/stat.py
python W01/controlli.py
python W01/rapporto.py
