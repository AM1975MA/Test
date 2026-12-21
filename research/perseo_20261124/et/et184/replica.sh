#!/usr/bin/env bash
# Avviare dalla directory di estrazione, nessun accesso alla rete.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
src=$(cd "$(dirname "$0")" && pwd)
if [[ $# -eq 0 ]]; then
 python -B "$src/verifica.py"
 exit 0
fi
inputs=$(cd "$1" && pwd)
dst=$(mktemp -d "$PWD/perseo184.XXXXXXXX")
cd "$dst"
echo "$dst"
check(){ printf '%s  %s\n' "$1" "$inputs/$2" | sha256sum --check -; }
check 2d629d0adb38453f28640f5c111bc6bf7b3b8d00c9ba01e9244d4f5f34faabf8 Perseo_ET182.zip
check 823cfb8dd1fcb9fb7c3335ba17716d6f28b81636d77ccc65499a30886d62843d Perseo_ET183.zip
unzip -qo "$inputs/Perseo_ET182.zip" 'et182/*'
bash et182/replica.sh "$inputs" --parita >prep.log
cd replica_et182.*
cp -r ../et182/out/. et182/out/
unzip -qo "$inputs/Perseo_ET183.zip" et183/out/regole.json et183/nav_locali.csv.gz
mkdir -p tmp184 et184/out
cp "$src"/*.py et184/
python -B et184/motore.py prep
python -B et184/motore.py train
python -B et184/selezione.py
cmp et184/out/sigillo.txt "$src/out/sigillo.txt"
python -B et184/motore.py valid
python -B et184/blocchi.py
python -B et184/risultati.py
python -B et184/diagnosi.py
python -B et184/controllo.py
python -B et184/controllo.py raw
python -B et184/sensibilita.py
python -B et184/descrittive.py
python -B et184/controllo_stress.py
cp et184/indipendente.py tmp184/
python -B tmp184/indipendente.py >revisione.txt
python -B - "$src" <<'PY'
from pathlib import Path
import gzip,sys,hashlib
def read(p):
 with (gzip.open(p,'rb') if p.suffix=='.gz' else p.open('rb')) as f:return hashlib.file_digest(f,'sha256').digest()
here=Path('et184/out')
paths=list(here.glob('*'))
for f in paths:
 assert read(f)==read(Path(sys.argv[1])/'out'/f.name),f.name
print(len(paths),'risultati replicati e confrontati')
PY
echo "Risultati in $PWD/et184/out"
