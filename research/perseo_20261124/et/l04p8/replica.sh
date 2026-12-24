#!/bin/bash
set -euo pipefail
mkdir -p priv8
sha256sum --quiet -c p8/input.sha256
if [[ "${1:-}" = fit ]]; then
 for m in TR USA EU; do python -B p8/data8.py "$m"; done
 sha256sum --quiet -c p8/data.sha256
 bash p8/train8.sh
 sha256sum --quiet -c p8/paths.sha256
 python -B p8/select8.py
 sha256sum --quiet -c p8/locked.sha256
 bash p8/long8.sh
fi
for k in data paths locked extended; do sha256sum --quiet -c p8/$k.sha256; done
python -B p8/score8.py
python -B p8/audit8.py
sha256sum --quiet -c p8/results.sha256
echo REPLICA_OK
