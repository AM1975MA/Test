#!/usr/bin/env bash
# In una cartella nuova con W09/ e private/ come in fonti.sha256.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c W09/fonti.sha256
for dir in input inputs lib;do ln -sfn private "$dir";done
for n in 06 07 08; do unzip -oq private/ETF/Perseo_W$n.zip; done
unzip -oq private/ETF/Perseo_M4_Frequenza_Orizzonte_20261211.zip -d m4
mkdir -p rebuild
bash W09/setup.sh
bash W09/prepare.sh
sha256sum --quiet -c W08/u75/fonti.sha256
cp W08/u75/segnali.csv.gz rebuild/old.gz
python W08/u75/archivio.py
python W08/u75/verifica.py
cmp <(gzip -dc rebuild/old.gz) <(gzip -dc W08/u75/segnali.csv.gz)
bash W09/run_native.sh
for m in USA EU TR;do python W09/u109.py "$m";done
bash W09/run_parents.sh
for s in full prefix;do python W09/pairs.py "$s";done
for script in f7 brake risk grids dense account events prudente attribuzione controlli esecuzione senza_q soglia;do python W09/$script.py;done
python W09/rapporto.py
