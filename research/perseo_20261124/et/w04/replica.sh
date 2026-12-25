#!/usr/bin/env bash
# In una cartella nuova: W04 e input/ETF con i sei file in fonti.sha256.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [ "${PRONTO:-0}" != 1 ]; then
 head -6 W04/fonti.sha256 | sha256sum --quiet -c -
 for k in EQ12 EQ13T ET207 W02 W03; do unzip -qo "input/ETF/Perseo_$k.zip"; done
 unzip -qo input/ETF/Perseo_EQ17_dati.zip 'conto_TR/*'
 for t in A C;do cp esecuzione/$t/date* tmp12/$t/;done
 python eq13/prepara.py
fi
sha256sum --quiet -c W04/fonti.sha256
sha256sum --quiet -c W03/fonti.sha256
python W04/prepara.py
python W04/selezione.py TR USA EU
for m in TR USA EU; do
 AREA=$m python W04/conti.py
 AREA=$m python W04/riserva.py
done
python W04/stat.py
python W04/rapporto.py
