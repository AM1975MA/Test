#!/bin/bash
# Da usa/, con ../workhist/ come nella replica W06, copia privata delle fonti sotto inputs/
set -euo pipefail
sha256sum --quiet -c fonti.sha256
unzip -oq inputs/ETF/PERSEO_U44_*.zip
unzip -oq inputs/ETF_Research/OLC16*/*Input*.zip
unzip -oq inputs/ETF_Research/OLC16*/*Models*.zip
unzip -oq inputs/ETF_Research/OLC99*/*zip '*USA_SCORES.csv.gz'
unzip -oq inputs/ETF_Research/OLC100*/*SOURCE_FINAL.zip 'quotes/USA_SPY.csv'
unzip -oq inputs/ETF_Research/OLC100*/*FORWARD*.zip '*USA*.csv'
python annual.py
python score.py
python gate.py
