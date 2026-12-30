#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A="${1:?Indicare la cartella degli archivi privati}"
BASE="$PWD"
(cd "$A" && sha256sum -c "$BASE/f23/archivi.sha256")
mkdir -p tmp8/data sim8 sim19 sim20 sim21 sim22 sim23 out f23/{risultati,revisione,audit}
unzip -qo "$A/Perseo_F06.zip" -d orig
unzip -qo "$A/Perseo_F07.zip" 'sim3/*'
unzip -qo "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*' -d tmp8/data
unzip -qo "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d tmp8/data
unzip -qo "$A/Perseo_W17.zip" 'W17/privato/universo.csv' -d tmp8/data
unzip -qo "$A/Perseo_F08.zip" 'f08/mercato.py'
python3 -B f08/mercato.py tmp8/data orig sim8
unzip -qo "$A/Perseo_F13.zip" 'sim13r/*'
unzip -qo "$A/Perseo_F17.zip" 'sim17r/*'
unzip -qo "$A/Perseo_F18.zip" 'f18/*'
grep -v '^.*  sim14/' f18/ingressi.sha256 |sha256sum --quiet -c -
unzip -qo "$A/Perseo_F19.zip" "f19/*" "sim19/*"
sha256sum --quiet -c f19/privati.sha256
unzip -qo "$A/Perseo_F20.zip" "f20/*" "sim20/*"
sha256sum --quiet -c f20/privati.sha256
unzip -qo "$A/Perseo_F21.zip" "f21/*" "sim21/*"
sha256sum --quiet -c f21/privati.sha256
unzip -qo "$A/Perseo_F22.zip" "f22/*" "sim22/*"
grep '  sim22/' f22/privati.sha256 |sha256sum --quiet -c -
echo OK
