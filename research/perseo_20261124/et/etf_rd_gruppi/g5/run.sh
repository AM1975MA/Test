#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
P="$PWD"
A="$(cd "${1:?Indicare la cartella degli archivi privati}" && pwd)"
if [ -e g5priv/TR_FULL_G5.npz ]; then
  echo "Preparare una cartella di calcolo pulita contenente solo g5/" >&2
  exit 1
fi
(cd "$A" && sha256sum --quiet -c "$P/g5/ingressi.sha256")
mkdir -p g5priv out
unzip -qo "$A/Perseo_G4_archivio.zip" 'g4/*'
bash g4/prepara.sh "$A"
for p in contabilita risultati tempi effetti indice destinazione valore livelli pesi calendario verifica grafico; do
  echo "$p"
  python3 "g5/$p.py"
done
sha256sum --quiet -c g5/tabelle.sha256
echo 'Tutte le tabelle coincidono'
