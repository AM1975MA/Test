#!/bin/bash
# Da una directory nuova che contiene W08, lib/ETF e gli input indicati nei manifesti.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c W08/fonti.sha256
ln -sfn lib input
unzip -qo lib/ETF/Perseo_W07.zip
unzip -qo lib/ETF/Perseo_W06.zip -d old
ln -sfn old/W06 W06
unzip -qo lib/ETF/Perseo_ET208.zip
mkdir -p orig/Perseo_F29/frozen
unzip -qo lib/ETF/*F7*.zip -d orig/Perseo_F29/frozen
sha256sum --quiet -c W08/u75/fonti.sha256
(cd W08/stati && bash replica.sh && python fase_usa.py)
python W08/u75/archivio.py
python W08/u75/verifica.py --continuo
cp W08/u75/sintesi.csv W08/u75/continuo.csv
cp W08/u75/scarti.csv W08/u75/scarti_continuo.csv
python W08/u75/verifica.py
python W08/u75/ordini.py
bash W06/storia.sh
python W08/ritardo.py
python W08/revisione/verifica.py
python W08/diagnosi.py
python W08/rapporto.py
