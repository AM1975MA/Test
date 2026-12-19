#!/bin/bash
set -euo pipefail
source et167/env.sh
sha256sum --quiet -c et167/inputs.sha256
sha256sum --quiet -c et165/locked.sha256
sha256sum --quiet -c et166/locked.sha256
for m in USA EU TR;do python et167/fit.py "$m";done
sha256sum --quiet -c et167/locked.sha256
for m in USA EU TR;do
 python et167/score.py "$m"
 python et167/economy.py "$m" all
done
python et167/check.py
python et167/extra.py
sha256sum --quiet -c et167/results.sha256
