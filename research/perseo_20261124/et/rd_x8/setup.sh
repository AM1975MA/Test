#!/bin/bash
set -euo pipefail
A=$(realpath "${1:?Indicare la cartella degli archivi Perseo}")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
(cd "$A" && sha256sum -c -) <x8/fonti.sha256
mkdir -p tmp8/tc/results tmp8/{data/{sim8,orig,fonte,sim13r},x3} x8/out private8
cp x8/motore.py tmp8/x3/
cd tmp8
unzip -qo "$A/Perseo_TC09_replica.zip"
sha256sum --quiet -c CONTENUTI.sha256
unzip -qo "$A/Perseo_X6.zip" -d replica6
(cd replica6 && sha256sum --quiet -c CONTENUTI.sha256)
unzip -qo "$A/Perseo_X7.zip" 'private7/*' 'x7/*.py' 'x7/privati.sha256' 'x7/out/scelta.csv'
sha256sum --quiet -c x7/privati.sha256
unzip -qo "$A/Perseo_F13.zip" 'sim13r/*_piani.npz' 'f13/rientri/mesi_forti.csv' -d data
unzip -qo "$A/Perseo_F06.zip" 'run/*_piani.npz' 'work/W31/privato/distanze/FULL_I.npz' -d data/orig
unzip -qo "$A/Perseo_X1_X2_archivio.zip" 'x1/mercato.py' 'x1/criteri.py' -d data/fonte
unzip -qo "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*.npz' -d data/fonte
unzip -qo "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d data/fonte
unzip -qo "$A/Perseo_W17.zip" 'W17/privato/universo.csv' -d data/fonte
python3 data/fonte/x1/mercato.py data/fonte data/orig data/sim8
