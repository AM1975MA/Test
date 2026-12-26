#!/bin/bash
# Lavorare su una copia. Le cartelle adm, scores, usa sono accanto a W07.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
ln -sfn inputs input
sha256sum --quiet -c W07/fonti.sha256
mkdir -p orig archive old
unzip -qo input/ETF/Perseo_W06.zip -d old
ln -sfn old/W06 W06
unzip -qo input/ETF/Perseo_ET208.zip
unzip -qo input/ETF/Perseo_EQ14.zip 'tmp12/*109.csv'
unzip -qo input/ETF/Perseo_F29_Ricerca.zip -d orig
unzip -qo input/ETF/*F7*.zip 'project/u87_esecuzione/*' 'project/u90/*' 'project/u91/risultati/piani_rotazioni.csv' 'project/u94/results/decisioni.csv.gz' -d orig/Perseo_F29/frozen
ln -sfn ../orig workhist/orig
ln -sfn ../input workhist/archivio
# Usa solo i due percorsi esistenti, con nomi completi.
for a in input/ETF_Research/*/EU_Original39_RH50_Checkpoint_20261031.zip input/ETF_Research/*/OLC100_20261112_SOURCE_FINAL.zip;do ln -sfn "$PWD/$a" archive/;done
unzip -qo input/ETF/Perseo_ET190.zip 'tmp190/conti*'
bash W06/storia.sh
(cd scores && bash run.sh)
(cd usa && mkdir -p results && bash replica.sh)
(cd adm && ln -sfn ../orig/Perseo_F29 Perseo_F29 && sha256sum --quiet -c fonti.sha256 && python pannelli.py USA EU TR && python ammissioni.py USA EU TR)
python W07/integra.py
python W07/donatori.py
python W07/verifica_mom.py
for m in TR USA EU; do
 python W07/piani.py "$m"
 python W07/calendario.py "$m"
done
python W07/conti.py
python W07/conti_cal.py
python W07/controlli.py
python W07/rapporto.py
