#!/usr/bin/env bash
# Da work/ con eq16v/ e i sei archivi di ricerca nella cartella ARCHIVI.
set -euo pipefail
: "${ARCHIVI:?Specificare la cartella dei sei archivi originali}"
[[ "$(basename "$PWD")" == work && -f eq16v/simula.py && ! -e eq12 && ! -e eq19b ]] || { echo "Usare una nuova cartella work con la sola eq16v"; exit 1; }
ARCHIVI=$(cd "$ARCHIVI" && pwd)
sums="$PWD/eq16v/archivi.sha256"
(cd "$ARCHIVI" && sha256sum -c "$sums")
unzip -qn "$ARCHIVI/Perseo_EQ19B.zip" 'work/*' -d ..
unzip -qn "$ARCHIVI/Perseo_EQ12.zip"
unzip -qn "$ARCHIVI/Perseo_EQ13.zip" 'eq13/conti.py' 'tmp12/AM.npz'
unzip -qn "$ARCHIVI/Perseo_EQ14.zip" 'tmp12/test_CM.npz' 'eq14/Pbase.csv' 'tmp12/prima/plans_TR_NO_CLUSTER.npz' 'et182/prices.py'
unzip -qn "$ARCHIVI/Perseo_EQ16.zip" 'work/eq16/decisioni.csv' 'work/tmp16/proposte*.csv' -d ..
unzip -qn "$ARCHIVI/Perseo_EQ17_dati.zip" 'conto_TR/barre.npz' 'eq17/episodi*.csv' 'eq17/configurazioni*.csv'
mkdir -p tmp12/C
export OPENBLAS_NUM_THREADS=1
python -W ignore eq16v/simula.py
python eq16v/memoria.py
python eq16v/analisi.py
