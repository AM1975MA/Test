#!/bin/bash
set -euo pipefail
A=$(realpath "${1:?Indicare la cartella degli archivi Perseo}")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
# Operare in una cartella di replica separata. Il pacchetto contiene i dati privati TC09 usati qui.
sha256sum -c tc10/ingressi.sha256
(cd "$A" && sha256sum --quiet -c -) < tc09/ingressi.sha256
mkdir -p data/{sim8,orig,fonte,sim13r}
unzip -qo "$A/Perseo_X3_X4.zip" 'x3/motore.py'
unzip -qo "$A/Perseo_F13.zip" 'sim13r/*_piani.npz' -d data
unzip -qo "$A/Perseo_F06.zip" 'run/*_piani.npz' 'work/W31/privato/distanze/FULL_I.npz' -d data/orig
unzip -qo "$A/Perseo_X1_X2_archivio.zip" 'x1/mercato.py' 'x1/criteri.py' -d data/fonte
unzip -qo "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*.npz' -d data/fonte
unzip -qo "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d data/fonte
python3 data/fonte/x1/mercato.py data/fonte data/orig data/sim8
bash tc10/avvio.sh "$A"
