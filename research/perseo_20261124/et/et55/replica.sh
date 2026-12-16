#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0
sha256sum -c et55/inputs.sha256
(cd et46 && sha256sum -c SHA256SUMS --ignore-missing)
mkdir -p et55/work/logs et55/out
parallel_jobs() {
  local name=$1
  shift
  local pids=() ids=() i
  for i in "$@"; do
    python -u "et55/$name.py" "$i" >"et55/work/logs/${name}_$i.txt" 2>&1 &
    pids+=("$!")
    ids+=("$i")
  done
  for i in "${!pids[@]}"; do
    wait "${pids[$i]}" || { cat "et55/work/logs/${name}_${ids[$i]}.txt"; return 1; }
    cat "et55/work/logs/${name}_${ids[$i]}.txt"
  done
}
python inputs/Perseo_F29/frozen/regenerate_f7.py --output et55/work/proof
parallel_jobs extract55 TR USA 159 175 191
parallel_jobs rank55 159 175 191 D159 D191
parallel_jobs pairs55 159 175 191 D159 D191
parallel_jobs native58 USA EU TR
python et55/forensic.py
python et55/switch56.py
python et55/weights57.py
python et55/accounts58.py
python et55/evaluate.py
python et55/archive.py
python et55/report.py
if [[ -f et55/SHA256SUMS ]]; then (cd et55 && sha256sum -c SHA256SUMS); fi
