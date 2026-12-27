set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
pids=()
for f in rev sost; do for sc in base stress1 stress2; do python W15/analisi.py "$f" "$sc" & pids+=($!);done;done
for p in "${pids[@]}"; do wait "$p";done
