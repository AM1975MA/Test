set -euo pipefail
for m in TR USA EU; do for k in R P L D M C; do for seed in 147 347; do
 test -s "priv11/${m}_${k}${seed}.pt"
 test -s "priv11/${m}_${k}${seed}.npz"
done; done; done
sha256sum p11/train11.py p11/train.sh p9/model.py priv11/*_[MCRDLP][13]47.npz >p11/paths.sha256
python -B p11/select11.py
sha256sum p11/select11.py p11/choices_*.csv p11/stack_*.csv p11/train_*.csv priv11/*_locked.npz >p11/locked.sha256
sha256sum priv11/*.pt >p11/weights.sha256
