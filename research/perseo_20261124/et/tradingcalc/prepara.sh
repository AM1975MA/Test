#!/bin/bash
set -euo pipefail
A=$(realpath "${1:?archivi}")
mkdir -p data/{sim8,orig,fonte,sim13r} private tc/results
(cd "$A" && sha256sum --quiet -c -) < tc/ingressi.sha256
unzip -qo "$A/Perseo_G5_archivio.zip" 'g5priv/*FULL*.npz' 'g5priv/tuttiE.csv'
unzip -qo "$A/Perseo_G6_archivio.zip" 'g6priv/percorsi*'
tar --zstd -xf g6priv/percorsi.tar.zst --wildcards '*FULL*'
grep FULL g6priv/percorsi.sha256 | sha256sum --quiet -c -
unzip -qo "$A/Perseo_X6.zip" -d replica6
(cd replica6 && sha256sum --quiet -c CONTENUTI.sha256)
unzip -qo "$A/Perseo_X3_X4.zip" 'x3/motore.py'
unzip -qo "$A/Perseo_F13.zip" 'sim13r/*_piani.npz' -d data
unzip -qo "$A/Perseo_F06.zip" 'run/*_piani.npz' 'work/W31/privato/distanze/FULL_I.npz' -d data/orig
unzip -qo "$A/Perseo_X1_X2_archivio.zip" 'x1/mercato.py' 'x1/criteri.py' -d data/fonte
unzip -qo "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*.npz' -d data/fonte
unzip -qo "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d data/fonte
python3 data/fonte/x1/mercato.py data/fonte data/orig data/sim8
