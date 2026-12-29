#!/usr/bin/env bash
# Da una directory vuota. Argomento = directory dei pacchetti privati Perseo.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
P=$(realpath "$(dirname "$0")")
A=$(realpath "$1")
test -z "$(ls -A)"
(cd "$A"; grep -E 'Perseo_(W09|W10|W16|W19|W20|W23|W28|W29|W31|ET|EQ|F29|Verifiche)' "$P/archivi.sha256" | sha256sum --quiet -c -)
mkdir -p D2/{tmp,inputs} rebuild/senza
for k in W09 W10 W16 W20 W28 W29; do unzip -qo "$A/Perseo_$k.zip" "$k/*.py"; done
unzip -p "$A/Perseo_W10.zip" W10/nominali.sha256 > W10/nominali.sha256
unzip -qo "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz'
sha256sum --quiet -c W10/nominali.sha256
unzip -qo "$A/Perseo_F29_Ricerca.zip" -d D2/inputs
unzip -qo "$A/Perseo_ET173.zip" 'et119/*' 'private/ETF/Perseo_Q*' -d D2
unzip -qo "$A/Perseo_ET181.zip" -d D2
unzip -qo "$A/Perseo_ET182.zip" 'et182/*' -d D2
unzip -qo "$A/Perseo_ET184.zip" 'et184/out/*.json' -d D2
unzip -qo "$A/Perseo_ET12_ET14_Ricerca.zip" 'et12/*' -d D2
(cd D2
 unzip -qo private/ETF/*Q_Ricerca* 'prova/*'
 g++ -O3 -ffp-contract=off -std=c++17 -fPIC -shared et182/trail.cpp -o tmp/trail.so
 for m in TR USA EU; do ln -s ../../rebuild/senza/grid_${m}d2.npz tmp/prices_$m.npz; done)
python3 W16/fit.py
unzip -p "$A/Perseo_W09.zip" verifiche/senza/param.csv | cmp - rebuild/senza/param.csv
python3 W16/griglie.py
unzip -qo "$A/Perseo_W31.zip" 'W31/privato/distanze/*_I.npz' 'W31/privato/seg_*' 'W31/privato/test_*'
unzip -qo "$A/Perseo_W28.zip" 'W28/privato/est_*'
unzip -qo "$A/Perseo_W23.zip" 'W23/privato/*_s11.npz'
unzip -p "$A/Perseo_W19.zip" W19/privato/matrici.zip >matrici.zip
for entry in attribuzione/attribuzione.py code/prenota.py out/prenotazione.csv; do
 unzip -p "$A/Perseo_Verifiche.zip" "$entry" >"$(basename "$entry")"
done
cp "$P"/{piani19,f03,inferenza,filiera}.py .
python3 piani19.py
python3 attribuzione.py
for m in TR USA EU; do python3 f03.py "$m"; done
python3 inferenza.py
