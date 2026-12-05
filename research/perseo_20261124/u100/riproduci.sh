#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
root=$(cd "$(dirname "$0")" && pwd)
cache=$1
work=$2
python "$root/tronca.py" "$cache" "$work/prezzi_corti"
for m in EU USA TR; do
    python "$root/prova.py" "$m" "$cache" "$work/full" 2026-11-02
    python "$root/prova.py" "$m" "$work/prezzi_corti" "$work/short" 2026-11-02
done
python "$root/valuta100.py" "$work/full" "$work/short" "$cache" "$work/risultati"
python "$root/figura.py" "$work/risultati"
