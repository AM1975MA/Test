#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
bash op1/setup.sh "${1:?Indicare la cartella con gli otto archivi}"
cd tmp
for a in market sim extra ante limiti; do python3 "../op1/$a.py"; done
if [[ -f ../priv/res_TR.json && -f ../priv/res_USA.json && -f ../priv/res_EU.json ]]; then
  python3 ../op1/verify.py
else
  echo 'Riscontro TC non richiesto alla rete. Per ripeterlo copiare le risposte storiche in priv e usare verify.py da tmp.'
fi
cd ..
python3 op1/report.py
node op1/valid.js /mnt/data/OP1/Perseo_OP1.html --static
