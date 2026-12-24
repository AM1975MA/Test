#!/bin/bash
set -euo pipefail
sha256sum --quiet -c p9/input.sha256 p10/input.sha256
if [[ ! -f priv9/TR_X.npy ]]; then bash p9/build.sh; fi
sha256sum --quiet -c p9/data.sha256 p9/paths.sha256 p9/locked.sha256
python -B p9/diagnose.py inputs
python -B p10/smoke.py
if [[ "${1:-}" = fit ]]; then
 bash p10/train.sh
 sha256sum --quiet -c p10/paths.sha256
fi
python -B p10/select10.py
sha256sum --quiet -c p10/paths.sha256 p10/locked.sha256
python -B p10/attention.py
python -B p10/score10.py
python -B p10/check10.py
python -B p10/extra.py
sha256sum --quiet -c p10/results.sha256
echo REPLICA_OK
