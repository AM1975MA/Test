#!/bin/bash
set -euo pipefail
for m in TR USA EU; do for k in A B P; do for seed in 147 347; do
 test -s "priv10/${m}_${k}${seed}.pt"
 test -s "priv10/${m}_${k}${seed}.npz"
done; done; done
sha256sum p10/train10.py p10/train.sh priv10/*_[ABP][13]47.npz >p10/paths.sha256
python -B p10/select10.py
sha256sum p10/select10.py p10/choices_*.csv p10/train_*.csv priv10/*_locked.npz >p10/locked.sha256
sha256sum priv10/*.pt >p10/weights.sha256
