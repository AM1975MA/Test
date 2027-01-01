#!/bin/bash
set -euo pipefail
A=$(realpath "${1:?Indicare la cartella degli archivi Perseo}")
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
(cd "$A" && sha256sum --quiet -c -) < t11/archivi.sha256
mkdir -p base/tc/results
cd base
unzip -qo "$A/Perseo_TC10_replica.zip"
sha256sum --quiet -c CONTENUTI.sha256
mkdir -p data/{sim8,orig,fonte,sim13r}
unzip -qo "$A/Perseo_X3_X4.zip" 'x3/motore.py'
unzip -qo "$A/Perseo_F13.zip" 'sim13r/*_piani.npz' -d data
unzip -qo "$A/Perseo_F06.zip" 'run/*_piani.npz' 'work/W31/privato/distanze/FULL_I.npz' -d data/orig
unzip -qo "$A/Perseo_X1_X2_archivio.zip" 'x1/mercato.py' 'x1/criteri.py' -d data/fonte
unzip -qo "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*.npz' -d data/fonte
unzip -qo "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d data/fonte
python3 data/fonte/x1/mercato.py data/fonte data/orig data/sim8
python3 -u ../t11/motivo.py
python3 -u ../t11/conti11.py "$A"
python3 -u ../t13/calcolo.py
python3 -u ../t13/robustezza.py
python3 -u ../t13/durata.py
python3 -u ../t13/esecuzione.py
python3 -u ../t13/tenuta.py
cd ..
python3 t13/verifica.py
python3 t13/verifica_E.py
python3 t13/audit.py
python3 t13/sintesi.py
if test -f t13/esiti.sha256; then sha256sum --quiet -c t13/esiti.sha256; fi
