set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c et168/inputs.sha256
sha256sum --quiet -c et169/ref.sha256
for m in USA EU TR; do python et169/train.py "$m" all; done
python et169/score.py
python et169/audit.py all
