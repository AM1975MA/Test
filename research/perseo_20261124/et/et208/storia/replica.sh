#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
# Avviare dalla copia privata di ET207, con il percorso al checkout storico come primo argomento.
G="${1:?Percorso al checkout storico AM1975MA/Test 9306d9bbfdd1d68ec49eec23cc27c2075a713bdc}/research/perseo_20261124"
D=workhist
mkdir -p "$D"
for x in "$G"/u76/results/TR/CANDIDATI_202{0..6}.csv.gz "$G"/u87_selezione/results/CANDIDATI_TR.csv.gz "$G"/u87_esecuzione/GIORNI_{STORIA,CODA_TR}.csv.gz "$G"/u90/risultati/SEGNALI_TR.csv; do cp "$x" "$D/"; done
awk 'NR==1 || /^TR,15,/' "$G/u75/SEGNALI.csv" > "$D/SEGNALI.csv"
sha256sum --quiet -c et208/storia/fonti.sha256
unzip -qn inputs208/ETF/Perseo_EQ14.zip 'tmp12/TR_109.csv' 'tmp12/TR_audit.csv' 'tmp12/autoTR.npz' -d "$D"
unzip -qn "$D/archivio/ETF/Perseo_F29_Ricerca.zip" -d "$D/orig"
unzip -qn "$D/archivio/ETF/Perseo_F7_PROMOSSO_20261211(1).zip" 'project/u87_esecuzione/NASTRO*' 'project/u87_esecuzione/storia.py' 'project/u90/risultati/ORDINI_TR.csv.gz' -d "$D/orig/Perseo_F29/frozen"
python -B et208/storia/verifica.py
python -B et208/storia/primo.py
