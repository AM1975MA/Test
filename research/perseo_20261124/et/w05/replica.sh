#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c W05/fonti.sha256
unzip -qo input/ETF/Perseo_ET209.zip
sha256sum --quiet -c ET209.sha256
unzip -qo input/ETF/Perseo_W04.zip
sed '/python W04\/prepara.py/,$d' W04/replica.sh | bash
unzip -qo input/ETF/Perseo_ET182.zip 'et182/disegno/mask_*.npy'
sha256sum --quiet -c et209/input.sha256
python W05/prepara.py
for m in TR USA EU; do
 python W05/segnali.py "$m"
 AREA="$m" JOBS=2 python W05/conti.py
 AREA="$m" python W05/audit.py
done
AREA=EU python W05/precisione.py
python W05/fonti.py
python W05/stat.py
python - <<'PY'
import pandas as pd,numpy as np
x=np.load('tmp12/prices_TR.npz')['dates']
np.save('W05/calendario_TR.npy',x[x>=np.datetime64('2022-04-01')])
for a,h in pd.read_csv("W05/sintesi.csv").groupby("area"):h.to_csv("W05/sintesi_"+a+".csv",index=False)
PY
python W05/rapporto.py
