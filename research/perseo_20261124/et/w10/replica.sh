#!/usr/bin/env bash
# Dalla radice della replica W09 conclusa con successo.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c W10/fonti.sha256
unzip -oq supplementi/ETF/Perseo_EQ17_dati.zip 'conto_TR/assi.npz' 'conto_TR/barre.npz'
sha256sum --quiet -c W10/nominali.sha256
pids=()
for m in TR USA EU; do python W10/ridge.py "$m" & pids+=("$!"); done
python W10/universi.py
python W10/conto_test.py --nominale
for pid in "${pids[@]}"; do wait "$pid"; done
python W10/selezione.py
python W10/conto_volumi.py
python W10/vigilia.py
python W10/statistiche.py
python W10/revisione.py
if test -f W10/esiti.sha256; then sha256sum --quiet -c W10/esiti.sha256; fi
echo 'Replica W10 conclusa'
