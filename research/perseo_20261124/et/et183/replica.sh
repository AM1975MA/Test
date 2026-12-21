#!/usr/bin/env bash
# Dal pacchetto ET183 estratto. La replica completa ricostruisce anche i singoli conti.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
src=$(cd "$(dirname "$0")" && pwd)
if [[ $# -eq 0 ]]; then
 python -B "$src/verifica.py"
 exit 0
fi
inputs=$(cd "$1" && pwd)
test -s "$src/eurusd.csv"
dst=$(mktemp -d "$PWD/perseo183.XXXXXXXX")
cd "$dst"
echo "$dst"
printf '%s  %s\n' 2d629d0adb38453f28640f5c111bc6bf7b3b8d00c9ba01e9244d4f5f34faabf8 "$inputs/Perseo_ET182.zip" | sha256sum --check -
unzip -qo "$inputs/Perseo_ET182.zip" 'et182/*'
bash et182/replica.sh "$inputs" --parita >prep.log
cd replica_et182.*
cp -r ../et182/out/. et182/out/
mkdir -p tmp183 et183/out
cp "$src"/*.py "$src"/*.cpp "$src"/eurusd.csv et183/
PYTHONPATH=et182 python -B - <<'PY'
from cross import *
setup()
combine()
for stage,rs in [('train',TRAIN),('valid',VALID)]:
 pred=pool(train,[('D',r) for r in rs],7)
 np.savez(W/f'grid_{stage}.npz',R=rs,P=np.stack(pred))
PY
g++ -std=c++17 -O3 -ffp-contract=off -fopenmp -fPIC -shared et183/frontiera.cpp -o tmp183/mix.so
g++ -std=c++17 -O3 -ffp-contract=off -fopenmp -fPIC -shared et183/blocchi.cpp -o tmp183/boot.so
python -B et183/serie.py
python -B et183/serie.py raw
python -B et183/parita.py scelta
python -B et183/selezione.py scelta
python -B et183/selezione.py verifica
python -B et183/parita.py verifica
python -B et183/parita.py tutti
python -B et183/frontiere.py
python -B et183/valuta.py
python -B et183/incertezza.py
python -B et183/diagnosi.py
python -B et183/ricontrolla.py taglio
python -B et183/ricontrolla.py
PYTHONPATH=et183 python -B - <<'PY'
from base183 import *
np.savez_compressed(U/'indici.npz',**{n:load(n,fx=False) for n in RULES})
PY
python -B et183/verifica.py
cp "$src/rapporto.py" et183/rapporto.py
python -B et183/rapporto.py
echo "Risultati in $PWD/et183/out"
