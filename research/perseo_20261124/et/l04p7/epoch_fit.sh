#!/bin/bash
set -euo pipefail
sha256sum --quiet -c p7/paths.sha256
for m in TR USA EU; do for s in 147 {900..911}; do echo "$m $s"; done; done | xargs -P 7 -n 2 python -B p7/epoch_fit.py
