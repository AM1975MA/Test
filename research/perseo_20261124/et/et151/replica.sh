#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c et151/inputs.sha256
for t in train test paired month economy native;do python et151/$t.py;done
sha256sum --quiet -c et151/outputs.sha256
