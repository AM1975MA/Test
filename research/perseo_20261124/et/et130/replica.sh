#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p et130/{out,lock}
sha256sum --quiet -c et130/inputs.sha256
for file in dati costi rischio uscite modelli; do
    python3 "et130/${file}.py" --lock
done
sha256sum --quiet -c et130/first.sha256
sha256sum --quiet -c et130/second.sha256
for file in dati costi rischio uscite modelli; do
    python3 "et130/${file}.py" --score
done
python3 et130/rischio_check.py
python3 et130/inferenza.py
sha256sum --quiet -c et130/outputs.sha256
python3 et130/schede.py
sha256sum --quiet -c et130/report.sha256
echo "ET130 verified."
