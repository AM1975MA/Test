#!/usr/bin/env bash
# Lanciare dalla radice estratta, con Python 3.12 e gli input privati locali.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
src=$(cd "$(dirname "$0")" && pwd)
if [[ -f "$src/SHA256SUMS" ]]; then (cd "$src/.." && sha256sum --quiet --check et190/SHA256SUMS); fi
if [[ $# -eq 0 ]]; then
 python -B "$src/controlli.py" --check
 exit 0
fi
inputs=$(cd "$1" && pwd)
dst=$(mktemp -d "$PWD/perseo190.XXXXXXXX")
cd "$dst"
echo "$dst"
check(){ printf '%s  %s\n' "$1" "$inputs/$2" | sha256sum --check -; }
check 92c942cc27f8af6139c50cfe3df42c60389c2f8a22ae471e4fc3bbe3c0f4e226 Perseo_ET173.zip
check 1a005967b5351e78f7b1d04093d687a77c98aae37d0068999012a9b2ff216305 Perseo_ET181.zip
check 2d629d0adb38453f28640f5c111bc6bf7b3b8d00c9ba01e9244d4f5f34faabf8 Perseo_ET182.zip
check 9c3e4863b2104789e83bc9f0e5efd1fbedcafd3c0ff1ee77e16add4a8d4fe5a5 Perseo_ET184.zip
check b39795ea4cc828a4ac49eed60bfb81479aca534919e82b2e2bc6bd37d2f71599 Perseo_ET185.zip
check c361d982f373292a4f70873cbbff460a76a871774e361af15aa6a9c892b62f64 Perseo_ET186.zip
check 806249904e7422fa923fcbdf8f696272914647921dfed71f1206c92eb5bdacd1 Perseo_ET187.zip
check 7c1b22a2638391c8a0b756705cbff96d6a040dca5dd0b4b6ba043470b15aa990 Perseo_ET188.zip
check 36de1548d3dc08c65a1db4f606b6622f726dd9312e3a488a806887cdb00881a8 Perseo_ET189.zip
unzip -qo "$inputs/Perseo_ET182.zip" 'et182/*'
bash et182/replica.sh "$inputs" --parita >prep.log 2>&1
cd replica_et182.*
cp -r ../et182/out/. et182/out/
unzip -qo "$inputs/Perseo_ET184.zip" 'et184/*'
unzip -qo "$inputs/Perseo_ET185.zip" 'et185/*' 'tmp185/*'
unzip -qo "$inputs/Perseo_ET186.zip" 'et186/*' 'tmp186/*' 'extra186/*' 'Perseo_ET186.html'
sha256sum --quiet --check et186/SHA256SUMS
unzip -qo "$inputs/Perseo_ET187.zip"
sha256sum --quiet --check et187/SHA256SUMS
unzip -qo "$inputs/Perseo_ET188.zip"
sha256sum --quiet --check et188/SHA256SUMS
unzip -qo "$inputs/Perseo_ET189.zip"
sha256sum --quiet --check et189/SHA256SUMS
mkdir -p et190/out tmp190
cp "$src"/*.py et190/
python -B et190/riesegui.py
python -B et190/confronti.py
python -B et190/controlli.py
python -B et190/bande190.py
for f in "$src"/out/*.csv; do cmp "$f" "et190/out/$(basename "$f")"; done
if [[ -d "$src/../tmp190" ]]; then
 for f in "$src"/../tmp190/*; do cmp "$f" "tmp190/$(basename "$f")"; done
fi
echo "Risultati in $PWD/et190/out"
