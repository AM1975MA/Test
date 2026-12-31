#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD/x3"
for d in out privati sim8 sim13r fonte orig esiti5 privati5; do
    if [[ -e "$d" ]]; then echo "Usare una directory nuova contenente x3 e x5" >&2; exit 2; fi
done
sha256sum --quiet -c x5/basi.sha256
python3 x5/rumore.py
python3 x5/null_prob.py &
first=$!
python3 x3/rumore.py &
second=$!
python3 x3/rumore_diretto.py &
third=$!
python3 x3/rumore_storico.py
wait "$first"
wait "$second"
wait "$third"
for i in 1 2 3 4; do
    python3 x5/null_prob.py "$i" &
    pids[$i]=$!
done
for i in 1 2 3 4; do wait "${pids[$i]}"; done
python3 x5/ripeti_null.py
bash x3/prepara.sh "${1:?Indicare la directory dei sei archivi}"
cp x5/controlli/calendario_date.csv out/
python3 x3/storico.py
sha256sum --quiet -c x5/x4.sums
touch esiti5/replica.ok
python3 x5/pannelli.py
python3 x5/code_estreme.py
python3 x5/quantita.py
python3 x5/probabilita.py &
prob=$!
python3 x5/residui.py
wait "$prob"
python3 x5/attribuzione.py
python3 x5/ampiezza.py
python3 x5/verifica.py
python3 x5/controlli.py
