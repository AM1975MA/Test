#!/bin/bash
# Partire con la sola cartella g1 e gli zip originali in una directory esterna.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A="$(cd "${1:?Indicare la directory degli archivi Perseo}" && pwd)"
P=$PWD
[ ! -d gpriv ] || { echo "Usare una radice nuova per non sovrascrivere la replica precedente";exit 1; }
mkdir -p tmp8/data sim8 gpriv
(cd "$A" && sha256sum --quiet -c "$P/g1/files.sha256" && sha256sum --quiet -c "$P/g1/f26.sha256")
unzip -qo "$A/Perseo_F26.zip" 'f23/audit/*.py' 'sim26/*/FULL_conti.npz' 'sim26/*/FULL_scelte.csv'
unzip -qo "$A/Perseo_F06.zip" 'run/*_piani.npz' 'work/W31/privato/distanze/FULL_I.npz' -d orig
unzip -qo "$A/Perseo_F07.zip" 'sim3/TR_nav.npz'
unzip -qo "$A/Perseo_F08.zip" 'f08/mercato.py'
unzip -qo "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*.npz' -d tmp8/data
unzip -qo "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d tmp8/data
unzip -qo "$A/Perseo_W17.zip" 'W17/privato/universo.csv' -d tmp8/data
python3 f08/mercato.py tmp8/data orig sim8
sha256sum --quiet -c g1/ingressi.sha256
bash g1/replica.sh "$A"
g++ -std=c++17 -O3 -march=native -ffp-contract=off -fPIC -shared g1/rete.cpp -o gpriv/rete.so
python3 g1/dati.py TR USA EU
python3 g1/stima.py TR USA EU
for file in analisi attribuzione attriti cambi ponte rischio conferma_rischio scarto robustezza verifica
do
  python3 "g1/$file.py"
done
