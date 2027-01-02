#!/usr/bin/env bash
# Da una copia privata con ht3, priv e verify allo stesso livello.
set -euo pipefail
cd "$(dirname "$0")"
test ! -e ../ht2
test ! -e privati/conto_TR
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
sha256sum --quiet -c ingressi.sha256
mkdir -p out privati
unzip -q ../priv/Perseo_HTR2.zip 'ht2/privati/*' -d ..
unzip -q ../verify/ETF/Perseo_EQ17_dati.zip conto_TR/assi.npz conto_TR/barre.npz -d privati
for n in base rischio vendite coda capacita riscontro; do
 echo "$n"
 python -B "$n.py"
done
sha256sum --quiet -c risultati.sha256
