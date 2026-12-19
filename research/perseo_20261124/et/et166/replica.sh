#!/bin/bash
set -euo pipefail
source et166/env.sh
sha256sum --quiet -c et166/inputs.sha256
unzip -qo private/ETF/Perseo_ET165.zip
sha256sum --quiet -c et165/locked.sha256
for m in USA EU TR;do
 python -W ignore et166/build.py "$m" all
 python et166/fit.py "$m" all
done
sha256sum --quiet -c et166/locked.sha256
for m in USA EU TR;do
 python et166/groups.py "$m" all
 python et166/single.py "$m" all
done
python -W ignore et166/check.py all >et166/validation.txt
python et166/examples.py all
sha256sum --quiet -c et166/results.sha256
