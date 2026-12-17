#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et119/inputs.sha256
sha256sum --quiet -c et122/inputs.sha256
sha256sum --quiet -c et122/sources.sha256
if [[ "${1:-check}" == full ]]; then
    export ET79_Q=$(mktemp -d)
    trap 'rm -rf -- "$ET79_Q"' EXIT
    python3 -c 'import sys;sys.path.insert(0,"et79");import core79;core79.restore()'
    python3 et122/lock.py
    sha256sum --quiet -c et122/locked.sha256
    python3 et122/score.py
    python3 et122/book.py
    python3 et122/infer.py
fi
sha256sum --quiet -c et122/locked.sha256
python3 et122/check.py
sha256sum --quiet -c et122/outputs.sha256
