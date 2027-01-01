#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A="$(cd "${1:?Indicare la cartella dei 14 archivi privati}" && pwd)"
bash g9/prepara.sh "$A"
for p in esiti impara conti9 coda separa stallo frizioni ricalcolo verifica9 grafico;do
  echo "G9 · $p"
  python3 "g9/$p.py"
done
for p in controllotc controllof;do
  python3 "g9/$p.py" export
  python3 "g9/$p.py" compare
done
sha256sum --quiet -c g9/tc.sha256
sha256sum --quiet -c g9/tcf.sha256
sha256sum --quiet -c g9/tabelle.sha256
echo 'Tutte le tabelle coincidono'
