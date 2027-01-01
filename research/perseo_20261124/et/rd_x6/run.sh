#!/bin/bash
set -euo pipefail
export PYTHONPATH="$PWD/x3:$PWD/x5" OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A="$(cd "${1:?Indicare la cartella dei sette archivi privati}" && pwd)"
for name in x3 x5 fonte sim8 out privati5 esiti6 privati6; do
  if test -e "$name"; then echo "Usare una cartella nuova con la sola directory x6"; exit 2; fi
done
(cd "$A" && echo "78980584f3cb2f5eb4e57c44b8c7439ae9d47498716911ff2dcd5067820d0eb6  Perseo_X5.zip" | sha256sum --quiet -c -)
unzip -qo "$A/Perseo_X5.zip" 'x3/*' 'x5/*'
mkdir -p esiti6 privati6
for j in 0 1 2 3; do python3 x6/nulla.py $j & p[$j]=$!; done
for j in 0 1 2 3; do wait "${p[$j]}"; done
python3 x6/nulla.py
python3 x3/rumore.py
python3 x3/rumore_diretto.py
unzip -qo "$A/Perseo_X5.zip" 'privati5/*' 'esiti5/*'
bash x3/prepara.sh "$A"
python3 x6/analisi.py
python3 x6/controlli.py
sha256sum --quiet -c x6/attesi.sha256
set -euo pipefail
mkdir -p esiti6 privati6
for j in 0 1 2 3; do python3 x6/nullo_b.py $j & p[$j]=$!; done
for j in 0 1 2 3; do wait "${p[$j]}"; done
python3 x6/nullo_b.py
python3 x6/durata.py
sha256sum --quiet -c x6/attesi_b.sha256
