#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A="$(cd "${1:?Indicare la directory degli archivi Perseo}" && pwd)"
P="$PWD"
(cd "$A" && sha256sum --quiet -c "$P/pr4/fonti.sha256")
mkdir -p pr4/out priv4/tc
bash pr3/prepara.sh "$A"
unzip -qo "$A/Perseo_G3_archivio.zip" 'g3priv/*_FULL_conto.npz'
unzip -qo "$A/Perseo_G8_archivio.zip" g8priv/TR_conto.npz g8priv/TR_robusto.npz g8priv/TR_orizzonti.npz
unzip -qo "$A/Perseo_F26.zip" 'f25/*' 'f26/*.py' 'f23/*' 'sim26/*/*_conti.npz' 'sim26/TR/FULL*'
unzip -qo "$A/Perseo_F17.zip" sim17r/TR_FULL_fit.npz
unzip -qo "$A/Perseo_F23.zip" 'sim23/TR_FULL_c*' sim23/TR_nav.npz
python3 pr3/prova.py FULL
python3 pr4/storia.py
python3 pr4/famiglia26.py TR
python3 pr4/prova4.py FULL
python3 pr4/prova4.py PARTI
python3 pr4/robustezza.py
python3 pr4/diagnosi.py
python3 pr4/episodi4.py
python3 pr4/capienza4.py
sha256sum --quiet -c pr4/risultati.sha256
