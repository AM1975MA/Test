#!/bin/bash
# New Linux directory with lean206/ and the five private Library archives in inputs/ETF/.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 DOTNET_CLI_TELEMETRY_OPTOUT=1
sha256sum --quiet -c lean206/input.sha256
for f in EQ12 EQ13T ET206 ET206_vincoli_TR; do unzip -qo "inputs/ETF/Perseo_$f.zip"; done
unzip -qo inputs/ETF/Perseo_EQ17_dati.zip 'conto_TR/*'
for tag in A C;do cp esecuzione/$tag/date_*.csv tmp12/$tag/;done
g++ -O3 -ffp-contract=off -fPIC -shared -std=c++17 et182/trail.cpp -o tmp12/trail.so
python eq13/prepara.py
sha256sum --quiet -c gap206/fonti.sha256
python gap206/prep.py
python lean206/export.py
python lean206/ties.py
mkdir -p Data/equity/usa/{map_files,factor_files}
while read -r hash path; do
 mkdir -p "$(dirname "$path")"
 if [ ! -f "$path" ]; then
  curl -fsSL "https://raw.githubusercontent.com/QuantConnect/Lean/78ec670f01303b9c2d6724b06af1033e3ceabbb3/$path" -o "$path"
 fi
done < lean206/metadata.sha256
bash lean206/build.sh
tail -n +2 results206/python.csv | cut -d, -f1 | xargs -n1 -P "${JOBS:-2}" bash -c 'bash lean206/one.sh "$1" || bash lean206/one.sh "$1"' _
python lean206/check.py
