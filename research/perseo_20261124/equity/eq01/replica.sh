#!/usr/bin/env bash
# Da Linux nella radice del pacchetto, con Python 3.12 e g++.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
case "${1:-dati}" in
 dati)
    python stock/ripristina.py
    python stock/audit_dati.py --matrici
    if test -f tmp/prices_USA.npz; then python stock/passivi.py; fi
    exit 0 ;;
 verifica|modello-u94) ;;
 *) echo "Usare dati, verifica o modello-u94";exit 2 ;;
esac
sha256sum --quiet -c stock/dipendenze.sha256
mkdir -p tmp193
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared et182/trail.cpp -o tmp/trail.so
python stock/pesi.py --check
if test "$1" = verifica; then
    python stock/ranking_check.py
    exit 0
fi
python stock/audit_dati.py --matrici
python stock/passivi.py
python stock/ranking.py
python stock/pesi.py --prefix
python stock/conto.py
python stock/confronto.py
python stock/diagnosi.py
python stock/periodi.py
cp tmpstock/{pesi_tempi,rank_f7,rank_u94}.csv stock/out/
python stock/attivo.py
