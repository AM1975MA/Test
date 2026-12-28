#!/bin/bash
# Dalla directory superiore a W26. Non utilizzare la radice della precedente prova.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
A=$(realpath "$1")
for k in W09 W10 W11 W13 W16 W17 W19 W20 W21 W24 W25 D2 conto_TR rebuild;do
 if [[ -e "$k" ]]; then echo "Utilizzare una nuova directory di replica";exit 1;fi
done
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W26/input.sha256")
for k in W25 W24 W21;do unzip -qo "$A/Perseo_$k.zip" "$k/*";done
bash W21/prepara.sh "$A"
bash W26/prepara.sh
(cd W26/origini && sha256sum --quiet -c input.sha256)
python W26/origini/origine.py
python W26/origini/verifica_piani.py
(cd W26/origini && sha256sum --quiet -c esiti.sha256)
for k in voti episodi settori componenti annidato;do python W26/$k.py;done
python W26/annidato.py B
PYTHONPATH=W26 python -c "from settori import calc;calc(True)"
python W26/annidato.py alt
python W26/risultati.py
python W26/fasi.py
sha256sum --quiet -c W26/esiti.sha256
sha256sum --quiet -c W26/privati.sha256
echo 'Replica W26 verificata'
