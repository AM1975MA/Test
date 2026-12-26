#!/bin/bash
set -euo pipefail
# Archivio U19 originale, verificato con le impronte del progetto.
sha256sum --quiet -c fonti.sha256
unzip -qo inputs/ETF/*U40*zip
unzip -qo inputs/*CHECKPOINT*zip
unzip -qo inputs/*DATI*zip 'data/*COMPACT*' 'data/*HYBRID*' 'data/*CLUSTER*' 'data/TR1846_OHLCV.npz'
for m in TR EU USA;do unzip -qo inputs/*MODELLI_$m.zip;done
unzip -qo ../adm/inputs/*U19*zip 'sources/parents/*/*/P0/results/calendar/*CLOSE*' 'sources/parents/*/*/P0/results/calendar/*OPEN*' 'sources/*/olc16_contextual_rank_20261102/src/*' 'results/DECISIONS.csv' 'results/CONTEXT_FITS.json' 'results/fits/*/*TRAIN_KEYS*' 'results/fits/*/PREDICTIONS.pkl'
for m in TR EU USA;do python modello.py "$m" & done
for j in $(jobs -p); do wait "$j";done
python audit.py
python prezzi.py
python verifica.py
python contesto.py pre
python confronto.py pre
python contesto.py
python confronto.py
