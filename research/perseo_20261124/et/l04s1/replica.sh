#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PERSEO_Q=raw/ETF/Perseo_Q_Ricerca_20261213.zip
mkdir -p run final
sha256sum --quiet -c prova/input.sha256
unzip -qo raw/ETF/Perseo_ET165.zip 'et165/*.npz'
unzip -qo raw/ETF/Perseo_ET172.zip
for key in forecasts groups pred; do sha256sum --quiet -c prova/$key.sha256; done
for m in USA EU TR; do
 python prova/replica.py "$m" all
 python prova/forecast.py "$m"
done
sha256sum --quiet -c prova/locked.sha256
for m in USA EU TR; do python prova/score.py "$m"; done
python prova/diagnosi.py
python prova/controlli_R.py
python -B prova/verifica_score.py
python -B prova/revisione.py
python - <<'PY'
import pandas as pd,glob
for key in ['summary','bands','years','coverage','months','replica','log']:
 d=pd.concat(pd.read_csv(p) for p in sorted(glob.glob('final/'+key+'*.csv')))
 d.to_csv('prova/'+key+'.csv',index=False,float_format='%.9g')
PY
