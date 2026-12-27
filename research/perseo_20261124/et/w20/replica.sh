#!/bin/bash
# Linux. Lanciare dalla directory che contiene W20. Leggere README.md.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
unset PYTHONOPTIMIZE
if [[ "$#" -ne 1 ]]; then echo "Specificare la cartella degli archivi oppure --w19-ricostruito"; exit 1; fi
if [[ -d W20/privato || -e Perseo_W20.pdf ]]; then echo "Usare una copia pulita del codice W20 senza privato e PDF."; exit 1; fi
if [[ "$1" != "--w19-ricostruito" ]]; then
 A=$(realpath "$1")
 if [[ -d W19 || -d D2 || -d rebuild ]]; then echo "Per una replica completa usare una directory nuova."; exit 1; fi
 (cd "$A" && sha256sum --quiet -c "$OLDPWD/W20/input.sha256")
 unzip -qo "$A/Perseo_W19.zip" 'W19/*' -x 'W19/privato/*'
 bash W19/replica.sh "$A"
fi
sha256sum --quiet -c W19/esiti.sha256
test -e W19/privato/piani/FULL/TR_B.npz
test -e W19/privato/isolato/FULL/TR_X123.npz
mkdir -p W20/privato
for test in motore separa statistica rischio parita robustezza; do
 python -B W20/"$test".py
done
python -B W20/audit.py > W20/controlli.txt
python -B W20/revisore.py > W20/revisore.txt
python -B W20/verificaD.py > W20/verificaD.txt
python -B W19/prefissi.py > W20/prefissi.txt
sha256sum -c W20/esiti.sha256
sha256sum -c W20/privati.sha256
python -B W20/rapporto.py
