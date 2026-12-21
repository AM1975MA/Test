#!/usr/bin/env bash
# Lanciare dalla radice estratta, con Python 3.12 e gli input privati locali.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
src=$(cd "$(dirname "$0")" && pwd)
if [[ -f "$src/SHA256SUMS" ]]; then (cd "$src/.." && sha256sum --quiet --check et185/SHA256SUMS); fi
if [[ $# -eq 0 ]]; then
 python -B "$src/controlla.py"
 exit 0
fi
inputs=$(cd "$1" && pwd)
dst=$(mktemp -d "$PWD/perseo185.XXXXXXXX")
cd "$dst"
echo "$dst"
check(){ printf '%s  %s\n' "$1" "$inputs/$2" | sha256sum --check -; }
check 92c942cc27f8af6139c50cfe3df42c60389c2f8a22ae471e4fc3bbe3c0f4e226 Perseo_ET173.zip
check 1a005967b5351e78f7b1d04093d687a77c98aae37d0068999012a9b2ff216305 Perseo_ET181.zip
check 2d629d0adb38453f28640f5c111bc6bf7b3b8d00c9ba01e9244d4f5f34faabf8 Perseo_ET182.zip
check 9c3e4863b2104789e83bc9f0e5efd1fbedcafd3c0ff1ee77e16add4a8d4fe5a5 Perseo_ET184.zip
unzip -qo "$inputs/Perseo_ET182.zip" 'et182/*'
bash et182/replica.sh "$inputs" --parita >prep.log 2>&1
cd replica_et182.*
cp -r ../et182/out/. et182/out/
unzip -qo "$inputs/Perseo_ET184.zip" 'et184/*'
mkdir -p et185/out
cp "$src"/*.py "$src"/PIANO.md et185/
python -B et185/motore.py train
python -B et185/scelta.py
cmp et185/out/scelte.json "$src/out/scelte.json"
python -B et185/motore.py valid
python -B et185/motore.py raw
python -B et185/campioni.py
python -B et185/segnali.py
if [[ -f et185/diagnosi.py ]]; then python -B et185/diagnosi.py; fi
if [[ -d "$src/../tmp185" ]]; then
 python -B et185/controlla.py --et184 --confronta "$src"
else
 python -B et185/controlla.py --et184
fi
echo "Risultati in $PWD/et185/out"
