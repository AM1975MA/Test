#!/usr/bin/env bash
# F04. Preparare una nuova directory r. A lato di r, inputs/ETF punta alla raccolta di ZIP.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
P=$(realpath "$(dirname "$0")")
R=$(realpath "$1") # radice F03
A=$(realpath ../inputs/ETF)
V=$(realpath "$2") # file privati ricostruiti, cartella nuovi
D=$(realpath "$3") # donatori W09 nella struttura di W09/fonti.sha256, con sottocartella ETF
test -z "$(ls -A)"
test -f "$4/inputs/Perseo_F29/frozen/project/u64/catalogo.py"
ln -s "$(realpath "$4/inputs")" orig
ln -s "$R/conto_TR" conto_TR
mkdir -p D2/tmp rebuild/{senza,full} check13 private/ETF
for k in et12 et119 prova inputs et180 et181 et28;do ln -s "$R/D2/$k" D2/;done
cp -r --reflink=auto "$R/D2/et182" D2/
cp "$R/D2/tmp/trail.so" D2/tmp/
cp D2/et182/disegno/plans* D2/tmp/
for k in 184 185 186 187 188;do
 mkdir -p D2/tmp$k D2/et$k/out
 unzip -oq "$A/Perseo_ET$k.zip" "et$k/*.py" -d D2
done
for k in 184 185; do unzip -oq "$A/Perseo_ET$k.zip" "et$k/out/*.json" -d D2; done
unzip -oq "$A/Perseo_ET186.zip" "et186/*.cpp" -d D2
unzip -oq "$A/Perseo_W06.zip" 'W06/*_fit.npz'
unzip -oq "$A/Perseo_W09.zip" 'W09/*'
for k in 10 11 12 13 14 15; do
 unzip -oq "$A/Perseo_W$k.zip" "W$k/*"
 while read -r sha name;do
    case "$name" in W$k/*|Perseo_W15.html) if test -f "$name";then mkdir -p "attesi/$(dirname "$name")";mv "$name" "attesi/$name";fi;; *) exit 10;;esac
 done <"W$k/esiti.sha256"
done
cp "$V/W09/ridge_full.csv.gz" W09/
cp "$V/rebuild/full/pairs.pkl" rebuild/full/
for m in TR USA EU; do
 ln -s "$R/rebuild/senza/grid_${m}d2.npz" rebuild/senza/
 ln -s "../../rebuild/senza/grid_${m}d2.npz" "D2/tmp/prices_$m.npz"
 unzip -p "$A/Perseo_W09.zip" "verifiche/${m}F7.csv" >"rebuild/${m}F7.csv"
done
unzip -p "$A/Perseo_W09.zip" verifiche/senza/s11.npy >rebuild/senza/s11.npy
while read -r hash path;do
 test "${path%%/*}" = private
 mkdir -p "$(dirname "$path")"
 if test -f "$A/$(basename "$path")"; then ln -s "$A/$(basename "$path")" "$path"
 else ln -s "$D/${path#private/}" "$path";fi
done < W09/fonti.sha256
sha256sum --quiet -c W09/fonti.sha256
python3 - <<'PY'
from pathlib import Path
src=Path('W09/senza_q.py').read_text()
exec(src[:src.index("s=src('brake')")]+src[src.index("s=src('dense')"):src.index("s=src('account')")])
PY
for m in TR USA EU;do python3 W10/ridge.py "$m";done
python3 W10/universi.py
python3 W10/conto_test.py --nominale
for k in selezione conto_volumi vigilia statistiche revisione;do python3 W10/$k.py;done
sha256sum --quiet -c W10/esiti.sha256
for n in 11 12;do
 sha256sum --quiet -c W$n/fonti.sha256
 p=episodi; if test "$n" = 12;then p=diagnosi;fi
 for k in prova statistiche "$p" revisione;do python3 W$n/$k.py;done
 sha256sum --quiet -c W$n/esiti.sha256
done
sha256sum --quiet -c "$P/versioni/sostitutivi.sha256"
g++ -O3 -std=c++17 -fPIC -shared D2/et182/trail.cpp -o W13/trail.so
mkdir -p W13/supp
for k in costruisci rigenera tagli calibra; do python3 W13/$k.py;done
for m in TR USA EU; do python3 W13/prova.py "$m";python3 W13/prova.py "$m" --liquido;done
for k in statistiche verifica diagnosi;do python3 W13/$k.py;done
sha256sum --quiet -c W13/esiti.sha256
sha256sum --quiet -c W14/fonti.sha256
g++ -O3 -std=c++17 -fPIC -shared D2/et182/trail.cpp -o W14/trail.so
for m in TR USA EU;do python3 W14/test.py "$m";python3 W14/coda.py "$m";done
python3 W14/verifica.py
sha256sum --quiet -c W14/esiti.sha256
sha256sum --quiet -c W15/fonti.sha256
bash W15/calcola.sh
bash W15/conti.sh
for p in controllo_trail verifica extra rapporto;do python3 W15/$p.py;done
sha256sum --quiet -c W15/esiti.sha256
