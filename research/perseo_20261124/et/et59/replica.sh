#!/usr/bin/env bash
# Run from a checkout with the ET55 private input workspace restored (see README).
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0
sha256sum --quiet -c et55/inputs.sha256
(cd et55 && sha256sum --quiet -c SHA256SUMS)
mkdir -p et59/{work/logs,out,tables}
parallel_jobs() {
  local name=$1
  shift
  local pids=() ids=() i arg
  for arg in "$@"; do
    python -u "et59/$name.py" "$arg" >"et59/work/logs/${name}_$arg.txt" 2>&1 &
    pids+=("$!")
    ids+=("$arg")
  done
  for i in "${!pids[@]}"; do
    wait "${pids[$i]}" || { cat "et59/work/logs/${name}_${ids[$i]}.txt"; return 1; }
    cat "et59/work/logs/${name}_${ids[$i]}.txt"
  done
}
parallel_jobs overlap TR 191 159
python -u et59/overlap.py match
parallel_jobs refit CAT RANK CLEAN P1 P2 P3
python -u et59/decisions.py adjust
parallel_jobs decisions USA EU TR
parallel_jobs accounts USA EU TR
python -u et59/evaluate.py
python -u et59/sources.py generate
pids=()
for m in USA EU TR; do
  (python -u et59/sources.py decide "$m" && python -u et59/sources.py account "$m") >"et59/work/logs/source_$m.txt" 2>&1 &
  pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid" || { cat et59/work/logs/source_*.txt; exit 1; }; done
cat et59/work/logs/source_*.txt
python -u et59/sources.py results
python -u et59/audit.py
python -u et59/private.py > et59/work/private.sha256
if [[ -f et59/private.sha256 ]]; then cmp et59/private.sha256 et59/work/private.sha256; fi
if [[ -f et59/SHA256SUMS ]]; then (cd et59 && sha256sum -c SHA256SUMS); fi
