#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for m in TR USA EU; do for k in R R2; do test -s p2/res_${m}_${k}.json; done; done
bash op2/setup.sh "$1"
g++ -O3 -std=c++17 -shared -fPIC op2/mix.cpp -o op2/em.so
cd tmp
for prog in data predict account stats risk adaptive check_mix stagnazione; do
    echo "$prog"
    python3 "../op2/$prog.py"
done
cd ..
(cd op2 && sha256sum --quiet -c tabelle.sha256)
if test -f op2/report.py; then python3 op2/report.py; fi
