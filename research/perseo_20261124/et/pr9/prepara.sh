#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
# Nella radice di PR8. tmp9/ contiene i dodici file storici del commit indicato in README.
mkdir -p tmp9 pr9/out priv9/tc
cd tmp9
f=code/Perseo_F29/frozen
mkdir -p "$f/corrette"
unzip -qo ../raw/ETF/Perseo_F29_Ricerca.zip '*/frozen/project/*py' '*/frozen/project/u76/results/TR/*' '*/frozen/project/u64/results/*' '*/frozen/project/u91/risultati/*' '*/frozen/plans/TR_F7.csv' -d code
unzip -qo ETF/Perseo_F7_PROMOSSO_20261211.zip 'project/u87_esecuzione/NASTRO_STORIA.csv.gz' 'project/u87_esecuzione/NASTRO_CODA_TR.csv.gz' 'project/u87_esecuzione/storia.py' 'project/u90/risultati/ORDINI_TR.csv.gz' 'project/u91/risultati/piani_rotazioni.csv' -d "$f"
ln -sf "$(realpath ../tmp8/data/Perseo_F29/frozen/corrette/TR.npz)" "$f/corrette/TR.npz"
unzip -qo ETF/Perseo_ET208.zip 'et208/storia/*'
unzip -qo ETF/Perseo_ET12_ET14_Ricerca.zip 'et12/dati/piani.csv'
unzip -qo ETF/Perseo_F04.zip 'privato/piani_ricalibrati.csv' 'tmp04/variante/*/TR_B.npz' 'tmp04/variante/FULL/s11.npz'
unzip -qo ETF/Perseo_W19.zip 'W19/piani.py' 'W19/privato/universi.npz'
unzip -qo ETF/Perseo_W08.zip 'W08/u75/segnali.csv.gz'
unzip -qo ETF/Perseo_ET173.zip 'et119/out/forecast*.gz'
unzip -qo ../tmp8x/ETF/Perseo_W07.zip 'scores/output/locali.csv.gz' 'scores/output/TR_score.csv.gz' 'adm/TR_elig.csv.gz'
unzip -qo ../tmp8x/ETF/Perseo_W06.zip 'W06/ingressi/TR.csv.gz'
unzip -qo ../tmp8x/ETF/Perseo_W09.zip 'W09/TR_piani.csv' 'W09/TR_MOMENTUM_2020.csv' 'W09/TR_U75.csv'
unzip -qo ETF/Perseo_F03.zip 'f03/dati/replica_u76.py'
