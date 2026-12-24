#!/bin/bash
set -euo pipefail
for m in TR USA EU; do for k in G D U P; do for seed in 147 347; do
 test -s "priv9/${m}_${k}${seed}.pt"
 test -s "priv9/${m}_${k}${seed}.npz"
done; done; done
sha256sum p9/model.py p9/train.py p9/train.sh priv9/*_[GDUP][13]47.npz >p9/paths.sha256
python -B p9/select9.py
sha256sum p9/select9.py p9/choices_*.csv p9/train_*.csv priv9/*_locked.npz >p9/locked.sha256
sha256sum priv9/*.pt >p9/weights.sha256
