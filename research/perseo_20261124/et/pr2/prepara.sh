#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A="$(cd "${1:?Indicare la directory degli archivi Perseo}" && pwd)"
P="$PWD"
(cd "$A" && sha256sum --quiet -c "$P/pr2/ingressi.sha256")
mkdir -p private pr2/out tmp8/data sim8 g3priv g4priv gpriv/rep out
unzip -qo "$A/Perseo_F13.zip" f13/rientri/mesi_forti.csv -d private
unzip -qo "$A/Perseo_G3_archivio.zip" 'g3/*' 'g1/*.sha256' 'g3priv/*_liq.npz' 'g3priv/*_state.npz'
unzip -qo "$A/Perseo_F26.zip" 'f23/audit/*.py'
unzip -qo "$A/Perseo_F06.zip" 'run/*_piani.npz' 'work/W31/privato/distanze/*_I.npz' -d orig
unzip -qo "$A/Perseo_F07.zip" 'sim3/TR_nav.npz'
unzip -qo "$A/Perseo_F08.zip" 'f08/mercato.py'
unzip -qo "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*.npz' -d tmp8/data
unzip -qo "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d tmp8/data
unzip -qo "$A/Perseo_W17.zip" 'W17/privato/universo.csv' -d tmp8/data
unzip -qo "$A/Perseo_F13.zip" 'sim13r/*_nav.npz' 'sim13r/*_piani.npz'
unzip -qo "$A/Perseo_F13.zip" 'sim13r/*_ordini.npz' -d g3priv
unzip -qo "$A/Perseo_F13.zip" 'f13/motore.py' -d gpriv/rep
grep -Ev 'treasury.csv|matrici.sha256' g3/ingressi.sha256 | sha256sum --quiet -c -
python3 f08/mercato.py tmp8/data orig sim8
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared g3/rapido.cpp -o g3priv/rapido.so
# Stessa verifica F23, con volumi v all'1% e costi base
sed "s/else (\.003,\.005,\.01)/else ((.0015,.001,.01) if sc[0]=='v' else (.003,.005,.01))/" f23/audit/verifica.py > pr2/verifica.py
