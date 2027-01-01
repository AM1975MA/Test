#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p out private
case "${1:-replay}" in
  full)
    A=$(realpath "${2:?Specificare la cartella degli otto archivi}")
    (cd "$A" && sha256sum -c - ) < origini.sha256
    unzip -qo "$A/Perseo_TC10_replica.zip" -d tc
    unzip -qo "$A/Perseo_Kronos.zip" -d kr
    bash setup.sh "$A"
    python3 motore_kr.py
    python3 simula.py
    python3 frequenza.py
    ;;
  replay)
    sha256sum --quiet -c percorsi.sha256
    ;;
  *) exit 2;;
esac
python3 riepilogo.py
python3 diagnosi.py
python3 controllo_tc.py
sha256sum -c tabelle.sha256
if test -f rapporto.py; then python3 rapporto.py; fi
