#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 JOBS=4
unset PYTHONOPTIMIZE
mkdir -p W26/{privato,riepiloghi}
sha256sum --quiet -c W25/privati.sha256
sha256sum --quiet -c W25/esiti.sha256
python W21/prefissi.py
for t in base KO;do
 mkdir -p W26/privato/$t
 if [[ $t == base ]];then src=W25; else src=W25/privato/KO; fi
 sed -E "s@W25/privato(/KO)?@W26/privato/$t@g" "$src/fit.py" > W26/privato/$t/fit.py
 python W26/privato/$t/fit.py
done
