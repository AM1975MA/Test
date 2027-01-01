#!/bin/bash
set -euo pipefail
A=$(realpath "$1")
(cd "$A" && sha256sum --quiet -c -) <va/fonti.sha256
mkdir -p va/out pv/{paths,ingressi}
unzip -qo "$A/Perseo_OP3_replica.zip" 'op3/*' 'p3/*'
unzip -qo "$A/Perseo_OP2_replica.zip" 'op2/*' 'p2/*'
sha256sum --quiet -c op2/privati.sha256
sha256sum --quiet -c op3/privati.sha256
bash op2/setup.sh "$A"
g++ -O3 -std=c++17 -shared -fPIC op2/mix.cpp -o op2/em.so
