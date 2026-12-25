#!/usr/bin/env bash
# Da una directory nuova col contenuto dello ZIP W02 e le fonti della Library sotto input/.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c W02/fonti.sha256
for k in EQ12 EQ13T ET206 ET207 ET208; do unzip -qo "input/ETF/Perseo_$k.zip"; done
unzip -qo input/ETF/Perseo_EQ17_dati.zip 'conto_TR/*'
unzip -qo input/ETF/Perseo_EQ14.zip 'eq14/*' 'tmp12/*109.csv' 'tmp12/*audit.csv' 'tmp12/auto*.npz'
for t in A C;do cp esecuzione/$t/date* tmp12/$t/;done
python eq13/prepara.py
mkdir -p archive
ln -s input inputs208
ln -s ../input workhist/archivio
ln -s ../orig workhist/orig
for x in input/ETF_Research/*/{EU_Original39_RH50_Checkpoint_20261031,OLC100_20261112_SOURCE_FINAL}.zip;do ln -s "$PWD/$x" archive/;done
unzip -qo input/ETF/Perseo_F29_Ricerca.zip -d orig
unzip -qo input/ETF/*F7*.zip 'project/u87_esecuzione/NASTRO*' 'project/u87_esecuzione/storia.py' 'project/u90/risultati/ORDINI*' 'project/u91/risultati/piani_rotazioni.csv' 'project/u94/results/decisioni.csv.gz' -d orig/Perseo_F29/frozen
sha256sum --quiet -c et208/input.sha256
sha256sum --quiet -c et208/storia/fonti.sha256
python eq14/ricostruisci.py USA EU TR
python et208/storia/verifica.py
python et208/storia/primo.py
python et208/conto/freno.py
python et208/conto/orologi.py
for k in annidato indipendente pari ua statistica allineati;do python "W02/$k.py";done
if [[ "${LEAN:-0}" == 1 ]]; then
 sha256sum --quiet -c lean206/metadata.sha256
 cp W02/lean/Original.txt lean206/src/Perseo206.cs
 python W02/lean/genera.py
 bash W02/lean/replica.sh
 python W02/lean/inizio.py
 bash W02/lean/ua.sh
fi
python W02/verifiche.py
python W02/copertura.py
python W02/prefissi.py
