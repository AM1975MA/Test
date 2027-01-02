#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A="$(cd "${1:?Indicare la directory degli archivi Perseo}" && pwd)"
P="$PWD"
(cd "$A" && sha256sum --quiet -c "$P/pr6/fonti.sha256")
sha256sum --quiet -c pr6/riferimenti.sha256
mkdir -p pr6/out priv6/tc priv6/analisi priv5
bash pr3/prepara.sh "$A"
unzip -qo "$A/Perseo_F13.zip" 'f13/*.py' 'sim13/TR*fit.npz' -d priv6/analisi
unzip -qo "$A/Perseo_F11.zip" 'f11/*.py' sim11/TR_nav.npz sim11/TR_piani.npz sim11/TR_settimane.csv -d priv6/analisi
unzip -qo "$A/Perseo_F12.zip" 'f12/*.py' sim12/TR_piani.npz sim12/TR_pesi.npz -d priv6/analisi
unzip -qo "$A/Perseo_G8_archivio.zip" 'g8priv/TR_*_scenari.npz' 'g8priv/TR_*_H.npz' 'g8priv/origini_tutte.csv' 'g8/cambio.py' 'g8/stima.py' 'g8/scenari.py' 'g8/orizzonti.py'
python3 pr6/tempi.py
cp priv6/tempi.csv pr6/out/tempi.csv
python3 pr6/verifica_z.py
python3 pr6/confronta.py
python3 pr6/controlli.py
python3 pr6/vigilia.py
sha256sum --quiet -c pr6/risultati.sha256
