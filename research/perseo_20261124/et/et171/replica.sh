set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c et168/inputs.sha256
sha256sum --quiet -c et171/ref.sha256
for m in USA EU TR; do python et171/train.py "$m" all; done
python et171/score.py
sha256sum --quiet -c et171/et170.sha256 && python et171/check.py
