#!/bin/bash
# Dalla radice che contiene g1 e g3 con i dati originali in una directory distinta.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A="$(cd "${1:?Indicare la directory degli archivi Perseo}" && pwd)"
P="$PWD"
T="${2:?Indicare il CSV della curva Treasury}"
test "$(sha256sum "$T" | cut -d' ' -f1)" = 6129a2afb5bf14bed8927391959fc645585db32b009156c0e4e83d5a8705286b
[ ! -d g3priv ] || { echo "Usare una radice nuova oppure una replica G1 senza G3"; exit 1; }
if [ ! -f gpriv/conti.npz ]; then bash g1/run.sh "$A"; fi
(cd "$A" && sha256sum --quiet -c "$P/g1/files.sha256" && sha256sum --quiet -c "$P/g1/f26.sha256")
mkdir g3priv
cp "$T" g3priv/treasury.csv
unzip -qo "$A/Perseo_F06.zip" 'work/W31/privato/distanze/*_I.npz' -d orig
unzip -qo "$A/Perseo_F13.zip" 'sim13r/*_nav.npz' 'sim13r/*_piani.npz'
unzip -qo "$A/Perseo_F13.zip" 'sim13r/*_ordini.npz' -d g3priv
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared g3/rapido.cpp -o g3priv/rapido.so
python3 g3/core.py
python3 g3/conti.py FULL
python3 g3/rapido.py
python3 g3/bilancio.py
python3 g3/tassi.py
python3 g3/esegui.py
python3 g3/liquidita.py
python3 g3/sintesi.py
python3 g3/incrocio.py
python3 g3/controllo.py
if [ -f g3/risultati.sha256 ]; then sha256sum --quiet -c g3/risultati.sha256; fi
