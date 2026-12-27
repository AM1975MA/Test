set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
pids=()
for m in TR USA EU; do python W15/conti.py "$m" & pids+=($!);done
for p in "${pids[@]}"; do wait "$p";done
