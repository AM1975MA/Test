#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
root=$(cd "$(dirname "$0")" && pwd)
cache=$1
work=$2
out="$work/risultati"
mkdir -p "$out"
python "$root/segnali.py"
for stage in vol periodi; do
    options=()
    if [[ $stage == periodi ]]; then options+=(--lock "$out/scelte.json"); fi
    for m in EU USA TR; do
        python "$root/stima.py" "$m" "$cache" "$work/dev_$stage" "$stage" 2023-12-31 "${options[@]}"
    done
    python "$root/valuta99.py" "$stage" "$work/dev_$stage" "$out"
done
python "$root/miscela.py" "$cache" "$out"
python "$root/prefisso.py" "$cache" "$work/barre_prefisso"
for m in EU USA TR; do
    python "$root/stima.py" "$m" "$cache" "$work/conferma" conferma 2026-11-02 --lock "$out/scelte.json"
    python "$root/stima.py" "$m" "$work/barre_prefisso" "$work/prefisso" conferma 2026-11-02 --lock "$out/scelte.json"
done
python "$root/valuta99.py" valuta "$work/conferma" "$out" --prefisso "$work/prefisso"
python "$root/figura.py" "$out" "$out/confronti.png"
