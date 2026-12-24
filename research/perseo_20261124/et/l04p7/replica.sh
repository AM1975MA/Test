#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p priv7
if [[ "${1:-}" = fit ]]; then
 python -B p7/data7.py
 bash p7/train_net.sh
 sha256sum --quiet -c p7/paths.sha256
 for m in TR USA EU; do python -B p7/classic.py "$m" & done
 wait
 python -B p7/select7.py
 for m in TR USA EU; do python -B p7/zero.py "$m"; done
fi
if [[ "${2:-}" = alt ]]; then
 python -B p7/inputs.py
 bash p7/net.sh
 python -B p7/contrast.py
fi
for k in input test data paths tree locked zero alt; do sha256sum --quiet -c p7/$k.sha256; done
python -B p7/sign7.py
python -B p7/checks7.py
python -B p7/prob7.py
python -B p7/diagnose.py
sha256sum --quiet -c p7/results.sha256
echo REPLICA_OK
