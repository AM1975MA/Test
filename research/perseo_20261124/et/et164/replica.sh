#!/bin/bash
set -euo pipefail
source et164/env.sh
sha256sum --quiet -c et164/inputs.sha256
unzip -qo private/ETF/Perseo_Q_Ricerca_20261213.zip -d inspect
for m in USA EU TR;do
 python et164/build.py "$m"
 python et164/fit.py "$m"
done
sha256sum --quiet -c et164/locked.sha256
for m in USA EU TR;do python et164/score.py "$m";done
python et164/economic.py
python et164/check.py
python et164/extra.py
sha256sum --quiet -c et164/results.sha256
