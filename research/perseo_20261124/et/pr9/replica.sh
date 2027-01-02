#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
# Partire dalla radice di PR8. Archivi elencati in input.sha256 e risposte archiviate in priv9/tc.
sha256sum --quiet -c pr9/input.sha256
bash pr9/prepara.sh
python3 pr9/origine.py
python3 pr9/scelta.py
python3 pr9/monte.py
for k in chip cina_tech blockchain intero; do python3 pr9/singoli.py "$k"; done
bash pr9/ripeti.sh storico inverso chip cina_tech blockchain tre monte mensile rango rango_mensile storico_senza monte_senza no_div no_F7 no_S11
for k in chip cina_tech blockchain intero; do python3 pr9/aggiunte.py "$k"; done
python3 pr9/date.py 0 1
python3 pr9/aggiunte.py diretto
python3 pr9/sintesi.py
python3 pr9/isola.py
python3 pr9/verifiche.py
python3 pr9/blocchi.py
sha256sum --quiet -c pr9/output.sha256
sha256sum --quiet -c pr9/privato.sha256
