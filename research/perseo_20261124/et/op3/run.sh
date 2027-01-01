#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
A=$(realpath "$1")
(cd "$A" && sha256sum --quiet -c -) <op3/fonti.sha256
mkdir -p p3 op3/out
unzip -qo "$A/Perseo_OP2_replica.zip" 'op2/*' 'p2/*'
sha256sum --quiet -c op2/privati.sha256
bash op2/setup.sh "$A"
g++ -O3 -std=c++17 -shared -fPIC op2/mix.cpp -o op2/em.so
cd tmp
for r in calendar3 choose3 engine stats3 uncertainty attrib oracle stress;do
    echo "$r"
    python3 "../op3/$r.py"
done
cd ..
(cd op3 && sha256sum --quiet -c tabelle.sha256)
if [ -e op3/privati.sha256 ];then sha256sum --quiet -c op3/privati.sha256;fi
if [ -e op3/report.py ];then python3 op3/report.py;fi
