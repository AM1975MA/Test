#!/bin/bash
set -euo pipefail
A=$(cd "${1:?cartella archivi}" && pwd)
P=$PWD
(cd "$A" && sha256sum --quiet -c "$P/x1/files.sha256")
mkdir -p tmp8/data orig sim8
unzip -qo "$A/Perseo_F06.zip" 'run/*_piani.npz' 'work/W31/privato/distanze/*_I.npz' -d orig
unzip -qo "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*.npz' -d tmp8/data
unzip -qo "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d tmp8/data
unzip -qo "$A/Perseo_W17.zip" 'W17/privato/universo.csv' -d tmp8/data
unzip -qo "$A/Perseo_F13.zip" 'sim13r/*_piani.npz' 'sim13r/*_nav.npz' 'sim13r/*_ordini.npz'
python3 x1/mercato.py tmp8/data orig sim8
unzip -qo "$A/Perseo_F07.zip" "sim3/TR_nav.npz"
sha256sum --quiet -c x1/ingressi.sha256
