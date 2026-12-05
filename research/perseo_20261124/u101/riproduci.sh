#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
root=$(cd "$(dirname "$0")" && pwd)
cache=$1
work=$2
python "$root/../u100/tronca.py" "$cache" "$work/cache_corta"
for m in EU USA TR; do
    python "$root/../u100/prova.py" "$m" "$work/cache_corta" "$work/u100_corta" 2025-06-30
    for lista in u100 ticker; do
        options=()
        if [[ "$lista" == ticker ]]; then options+=(--ticker-prima); fi
        python "$root/conferma.py" "$m" "$cache" "$work/$lista/full" 2026-11-02 "${options[@]}"
        python "$root/conferma.py" "$m" "$work/cache_corta" "$work/$lista/short" 2025-06-30 --u100-troncata "$work/u100_corta" "${options[@]}"
    done
done
for lista in u100 ticker; do
    options=()
    if [[ "$lista" == ticker ]]; then options+=(--ticker-prima); fi
    python "$root/valuta101.py" "$work/$lista/full" "$work/$lista/short" "$work/risultati/$lista" "${options[@]}"
done
