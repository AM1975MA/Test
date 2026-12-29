#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -ne 6 ]; then
  echo 'Uso: bash replica.sh F03_esiti F04_una F04_due F03_README radice_W21N destinazione' >&2
  exit 2
fi
src=$(dirname "$0")
mkdir -p "$6"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B "$src/ricevute.py"
python -B "$src/registro.py" "$5" "$6"
python -B "$src/sintesi.py" "$1" "$2/esiti" "$3/esiti" "$4" "$6"
python -B "$src/estremi.py" "$2" "$3" "$6"
for lag in 1 2; do
  folder=$2
  if [ "$lag" = 2 ]; then folder=$3; fi
  python -B "$src/bande.py" "$folder" "$6" "$lag"
  for area in TR USA EU; do
    python -B "$src/conti.py" "$folder" "$6" "$lag" "$area"
  done
done
