#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
root=$(cd "$(dirname "$0")" && pwd)
cache=$1
work=$2
out="$work/risultati"
mkdir -p "$out"
python "$root/dati.py" "$cache" "$out"
for stage in base velocita curvatura; do
    options=()
    if [[ $stage != base ]]; then options+=(--lock "$out/scelte.json"); fi
    if [[ $stage == curvatura ]]; then options+=(--geometria); fi
    for m in EU USA TR; do
        python "$root/traiettorie.py" "$m" "$cache" "$work/dev_$stage" "$stage" 2023-12-31 "${options[@]}"
    done
    python "$root/selezione.py" "$stage" "$work/dev_$stage" "$out"
done
for m in EU USA TR; do
    python "$root/ampiezza.py" sviluppo "$cache" "$work/dev_amp" --market "$m" --end 2023-12-31
done
python "$root/ampiezza.py" scegli "$work/dev_amp" "$out"
for m in EU USA TR; do
    for mode in conferma prefisso; do
        end=2026-11-02
        if [[ $mode == prefisso ]]; then end=2025-06-30; fi
        python "$root/traiettorie.py" "$m" "$cache" "$work/$mode" conferma "$end" --lock "$out/scelte.json"
        python "$root/traiettorie.py" "$m" "$cache" "$work/${mode}_cur" conferma "$end" --lock "$out/scelte.json" --geometria
        python "$root/ampiezza.py" conferma "$cache" "$work/${mode}_amp" --market "$m" --end "$end" --lock "$out/scelta_ampiezza.json"
    done
done
python "$root/valuta.py" "$work/conferma" "$work/prefisso" "$work/conferma_amp" "$work/prefisso_amp" "$out"
python "$root/valuta_curva.py" "$work/conferma_cur" "$work/prefisso_cur" "$out"
python "$root/grafico.py" "$work/conferma" "$work/conferma_cur" "$work/conferma_amp" "$out" "$cache"
for m in EU USA TR; do
    python "$root/analoghi.py" sviluppo "$cache" "$work/dev_ana" --market "$m" --end 2023-12-31
done
python "$root/analoghi.py" scegli "$work/dev_ana" "$out"
for m in EU USA TR; do
    python "$root/analoghi.py" conferma "$cache" "$work/conf_ana" --market "$m" --end 2026-11-02 --lock "$out/scelta_analoghi.json"
    python "$root/analoghi.py" conferma "$cache" "$work/pref_ana" --market "$m" --end 2025-06-30 --lock "$out/scelta_analoghi.json"
done
python "$root/valuta_analoghi.py" "$work/conf_ana" "$work/pref_ana" "$work/conferma" "$out" "$cache"
