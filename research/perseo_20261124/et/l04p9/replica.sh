#!/bin/bash
set -euo pipefail
mkdir -p priv9
sha256sum --quiet -c p9/input.sha256
if [[ ! -f priv9/TR_X.npy || "${1:-}" = fit ]]; then bash p9/build.sh; fi
sha256sum --quiet -c p9/data.sha256
python -B p9/diagnose.py inputs
if [[ "${1:-}" = fit ]]; then
 bash p9/train.sh
 sha256sum --quiet -c p9/paths.sha256
 python -B p9/select9.py
fi
sha256sum --quiet -c p9/locked.sha256
python -B p9/score9.py
python -B p9/audit9.py
python -B p9/learning9.py
python -B p9/rank9.py
python -B p9/diagnose.py
sha256sum --quiet -c p9/results.sha256
echo REPLICA_OK
