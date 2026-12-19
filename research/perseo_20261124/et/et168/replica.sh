set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c et168/inputs.sha256
sha256sum --quiet -c et168/references.sha256
for m in USA EU TR; do python et168/train.py "$m" all; done
python et168/score.py
python et168/check.py all
