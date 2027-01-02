#!/usr/bin/env bash
# Da una directory pulita con pr2/ e private/tc/ (risposte archiviate).
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
A=$(realpath "${1:?directory con i nove archivi di ingresso}")
test ! -e g3 && test ! -e sim8 || { echo "Usare una cartella di riproduzione pulita"; exit 1; }
bash pr2/prepara.sh "$A"
python -u pr2/base.py
python -u pr2/locali.py
python -u pr2/prove.py
pids=()
for a in TR USA EU; do
 python -u pr2/meta.py "$a" > "private/$a.log" 2>&1 &
 pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
python pr2/meta.py
python pr2/tc.py verify
python pr2/diagnosi.py
python pr2/bande.py
sha256sum -c pr2/risultati.sha256
