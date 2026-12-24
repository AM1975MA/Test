#!/bin/bash
set -euo pipefail
sha256sum --quiet -c p7/input.sha256
sha256sum --quiet -c p7/data.sha256
python -B p7/net.py
for m in TR USA EU; do for arch in T84D T84 T8 T4 Mean Own Dense; do echo "$m $arch"; done; done | xargs -P 7 -n 2 python -B p7/net.py
