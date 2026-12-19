set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c et168/inputs.sha256
sha256sum --quiet -c et170/ref.sha256
for m in USA EU TR; do python et170/train.py "$m" all; done
python et170/score.py
python et170/audit.py all
