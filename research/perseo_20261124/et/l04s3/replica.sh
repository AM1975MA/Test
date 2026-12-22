#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
export PERSEO_Q=raw/ETF/Perseo_Q_Ricerca_20261213.zip
mkdir -p priv3
# run/pred* erano file di lavoro preesistenti di L04S1. Nessuno script S3 li legge.
grep -v '  run/pred' s3/input.sha256 | sha256sum --quiet -c -
for key in prova/input prova/groups prova/forecasts s2/locked; do sha256sum --quiet -c "$key.sha256"; done
python -B s3/audit_time.py
python -B s3/sector.py
python -B s3/tails.py
sha256sum --quiet -c s3/locked.sha256
python -B s3/audit_pred.py
python -B s3/score.py
python -B s3/audit_score.py
python -B s3/realized.py
python -B s3/secondary.py
python -B s3/multiplicity.py
sha256sum --quiet -c s3/results.sha256
echo REPLICA_OK
