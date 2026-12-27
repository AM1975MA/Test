#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
base=$PWD
work=$(mktemp -d "$base/controllo13.XXXXXX")
cd "$work"
ln -s "$base"/{W06,D2,archive,tmp12,orig} .
mkdir -p W10 W09 rebuild rfit/rebuild/senza rfit/W09
cp "$base"/W10/{ridge,ranking}.py W10/
cp "$base"/W09/{*_MOMENTUM_2020.csv,*_marks.csv.gz,u109.py} W09/
ln -s "$base"/rebuild/{senza,full,prefix} rebuild/
ln -s "$base"/D2 rfit/D2
pids=()
for m in TR USA EU; do
 (python W10/ridge.py "$m" && python W09/u109.py "$m" && cmp "W09/${m}_piani.csv" "$base/W09/${m}_piani.csv" && cmp "W10/${m}_fit.npz" "$base/W10/${m}_fit.npz") & pids+=("$!")
done
(cd rfit; python "$base/rebuild/senza/fit.py" && cmp W09/storico_fit.csv "$base/W09/storico_fit.csv") & pids+=("$!")
python "$base/W09/f7.py"
for m in TR USA EU;do cmp "rebuild/${m}F7.csv" "$base/rebuild/${m}F7.csv";done
for pid in "${pids[@]}";do wait "$pid";done
