#!/bin/bash
set -euo pipefail
A=$(realpath "${1:?Indicare la cartella degli archivi Perseo}")
B=$(realpath "${2:?Indicare Perseo_X8.zip}")
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export X9_WORKERS=${X9_WORKERS:-2}
echo "2c039ffcf5dd9881503324a25486f5053389ddacf06db652f8abb3253e25f305  $B" | sha256sum -c -
unzip -qo "$B" 'x8/setup.sh' 'x8/fonti.sha256' 'x8/motore.py' 'private8/seg_*.parquet' 'private8/*_X7_*.npz'
bash x8/setup.sh "$A"
mkdir -p x9/out private9
cd tmp8
job(){
    local script="$1"
    shift
    local jobs=()
    for m in EU USA TR; do
        python3 "../x9/$script.py" "$m" "$@" &
        jobs+=("$!")
    done
    for pid in "${jobs[@]}"; do wait "$pid"; done
}
job base
python3 ../x9/coverage.py
job labels
python3 ../x9/learn.py
job sim
job analysis
python3 ../x9/analysis.py finish
python3 ../x9/confirm.py
job sim alt
job analysis alt
python3 ../x9/analysis.py finish alt
python3 ../x9/europe.py
