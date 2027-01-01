#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
A="$(cd "${1:?Indicare la directory degli archivi X6 e X7}" && pwd)"
export PYTHONPATH="$PWD/x7"
for d in x7 prev private7; do test ! -e "$d" || { echo "Usare una cartella nuova con x7g e le eventuali ricevute TradingCalc"; exit 1; };done
(cd "$A" && sha256sum --quiet -c "$OLDPWD/x7g/fonti.sha256")
unzip -q "$A/Perseo_X7.zip" 'x7/*' 'private7/*'
unzip -q "$A/Perseo_X6.zip" -d prev
sha256sum --quiet -c x7/privati.sha256
python3 x7g/rumore.py
python3 x7g/verifica_null.py
python3 x7g/analisi.py
python3 x7g/rumore_p.py
python3 x7g/parziale.py
if [[ -f private7g/tc_out.json ]];then
 python3 x7g/tc.py
 sha256sum -c x7g/attesi.sha256
else
 grep -v 'out/tc.csv' x7g/attesi.sha256 | sha256sum -c -
 echo "Manca la risposta salvata del servizio. Controllo TradingCalc non ripetuto."
fi
