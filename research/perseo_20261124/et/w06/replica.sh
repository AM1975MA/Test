#!/usr/bin/env bash
# Da una directory nuova con W06/ e input/ come da fonti.sha256
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c W06/fonti.sha256
cp W06/ingressi/* .
for k in W04 ET190;do unzip -oq input/ETF/Perseo_$k.zip;done
unzip -oq input/ETF/Perseo_W05.zip 'W05/*.py'
unzip -qo input/ETF/*U44*zip
sed '/python W04\/prepara.py/,$d' W04/replica.sh|bash -e
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c W02/fonti.sha256
unzip -qo input/ETF/Perseo_ET208.zip
unzip -qo input/ETF/Perseo_W02.zip
unzip -qo input/ETF/Perseo_ET209.zip
unzip -qo input/ETF/Perseo_ET182.zip 'et182/disegno/mask*'
sed -n '/^unzip -qo input\/ETF\/Perseo_EQ14.zip/p; /^mkdir -p archive/,/^python et208\/storia\/primo.py/p' W02/replica.sh | sed 's/ln -s /ln -sfn /g'|bash -e

cp et208/storia/verifica_{selezione,ordini}.csv W06/
bash W06/storia.sh
python W06/replica.py
bash W06/verifica.sh
(cd D2/et12;cp results/D2_parametri.csv ../parametri.csv; PYTHONPATH=code python -c "from previsione import train;train('D2')")
python W06/audit.py
python W06/origine.py
python W06/veto.py
for m in TR USA EU; do python W06/ridge.py "$m" & done
for job in $(jobs -p); do wait "$job";done
python W06/freno.py
for m in TR USA EU; do AREA=$m python W06/run.py & done
for job in $(jobs -p); do wait "$job";done
python W06/stat.py
for m in TR USA EU; do AREA=$m python W06/separa.py; done
python W06/convalida.py
python W06/rapporto.py
