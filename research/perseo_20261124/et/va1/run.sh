#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
bash va/setup.sh "$1"
for stage in core stima conti robusta intensita; do
  echo "VA1 $stage"
  (cd tmp && python3 "../va/$stage.py")
done
python3 va/rischio.py --prepara
if [ -e pv/riscontro/TR_Z_esito.json ]; then
  python3 va/rischio.py
else
  echo 'Per TradingCalc usare le risposte nella replica privata o ricalcolare i nove JSON con workflow.run_portfolio_tearsheet.'
fi
if [ -e va/risultati.sha256 ]; then
  sha256sum --quiet -c va/risultati.sha256
fi
if [ -e va/report.py ]; then python3 va/report.py; fi
