#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0
sha256sum --quiet -c et63/inputs.sha256
python -u et63/monkeys.py
python -u et63/verify.py
if [[ -f et63/SHA256SUMS ]]; then (cd et63 && sha256sum -c SHA256SUMS); fi
