#!/bin/bash
set -euo pipefail
A=$(cd "${1:?archivi}" && pwd)
P=$PWD
(cd "$A" && sha256sum --quiet -c "$P/x3/files.sha256")
mkdir -p fonte privati out
unzip -qo "$A/Perseo_X1_X2_archivio.zip" -d fonte
unzip -qo "$A/Perseo_W17.zip" 'W17/privato/universo.csv' -d fonte
unzip -qo "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*.npz' -d fonte
unzip -qo "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d fonte
(cd fonte && sha256sum --quiet -c CONTENUTI.sha256)
unzip -qo "$A/Perseo_F06.zip" 'run/*_piani.npz' 'work/W31/privato/distanze/FULL_I.npz' -d orig
unzip -qo "$A/Perseo_F13.zip" 'sim13r/*_piani.npz' 'sim13r/*_nav.npz' 'sim13r/*_ordini.npz'
python3 fonte/x1/mercato.py fonte orig sim8
grep -Ev '^.+ (sim3|sim26)/' fonte/x1/ingressi.sha256|sed 's|tmp8/data/|fonte/|'|sha256sum --quiet -c -
