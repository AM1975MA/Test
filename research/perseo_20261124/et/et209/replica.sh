#!/usr/bin/env bash
# Da directory pulita con et209/ e le fonti originali in src/ETF/
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et209/fonti.sha256
unzip -qo src/ETF/Perseo_F29_Ricerca.zip '*/corrette/*.npz' '*/project/u92/*.py' '*/project/u46/*.py' -d inputs
unzip -qo src/ETF/Perseo_EQ12.zip 'eq12/*' 'et12/*' 'et193/broker.py' 'et193/broker.cpp'
unzip -qo src/ETF/Perseo_EQ13T.zip 'et182/prices.py'
unzip -qo src/ETF/Perseo_ET182.zip 'et182/disegno/mask_*.npy' 'et182/trail.cpp'
unzip -qo src/ETF/Perseo_ET207.zip 'et207/conto.cpp'
unzip -qo src/ETF/Perseo_EQ17_dati.zip 'conto_TR/*'
unzip -qo src/ETF/Perseo_W03.zip 'W03/*'
mkdir -p tmp12
PYTHONPATH=eq12 python -c "from mercati import mercato; [mercato(z) for z in ('TR','USA','EU')]"
sha256sum --quiet -c et209/input.sha256
for s in prepara selezione conti statistica diagnosi controllo trasferimento verifica;do python "et209/$s.py";done
