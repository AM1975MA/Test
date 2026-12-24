#!/bin/bash
set -euo pipefail
mkdir -p priv10
sha256sum --quiet -c p9/data.sha256
sha256sum --quiet -c p10/input.sha256
for m in TR USA EU; do for i in A147 A347 B147 B347 P147 P347; do echo "$m ${i:0:1} ${i:1}"; done; done | xargs -P 8 -n 3 python -B p10/train10.py
