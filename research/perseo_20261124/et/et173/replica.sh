#!/usr/bin/env bash
# Run in a separate extracted copy of the private ZIP, from its top-level directory.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et173/inputs.sha256
if test -f compact.sha256; then sha256sum --quiet -c compact.sha256; else
 sha256sum --quiet -c et168/inputs.sha256
 sha256sum --quiet -c et172/pred.sha256
fi
if ! test -d q172; then unzip -q private/ETF/Perseo_Q_Ricerca_20261213.zip -d q172; fi
python et173/freeze.py all
sha256sum --quiet -c et173/frozen.sha256
python et173/score.py all
pids=()
for m in USA EU TR; do
 (python et173/audit_clock.py "$m" all && python et173/accounts.py "$m" && python et173/weights.py "$m") &
 pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
python et173/infer.py
python et173/weights.py summary
python et173/check.py
sha256sum --quiet -c et173/results.sha256
echo "ET173 OK"
