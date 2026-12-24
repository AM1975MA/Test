#!/bin/bash
set -euo pipefail
sha256sum --quiet -c p9/data.sha256
python -B p9/model.py >p9/gradient.txt
for m in TR USA EU; do for i in G147 G347 P147 P347 U147 U347 D147 D347; do echo "$m ${i:0:1} ${i:1}"; done; done | xargs -P 8 -n 3 python -B p9/train.py
