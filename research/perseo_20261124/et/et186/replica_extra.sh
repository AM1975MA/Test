#!/usr/bin/env bash
# Argomento: cartella della replica già ricostruita con et186/replica.sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
src=$(cd "$(dirname "$0")" && pwd)
cd "$1"
test -f tmp186/conti.npz
test -d et182
test "$PWD" != "$(cd "$src/.." && pwd)"
for f in diagnostica.py sensibilita.py; do
 if [[ ! -f "et186/$f" ]]; then cp "$src/$f" et186/; fi
 cmp "$src/$f" "et186/$f"
 python -B "et186/$f"
done
for f in "$src"/extra/*.csv; do cmp "$f" "extra186/$(basename "$f")"; done
if [[ -d "$src/../extra186" ]]; then
 for f in "$src"/../extra186/*.npz; do cmp "$f" "extra186/$(basename "$f")"; done
fi
echo "Verificata anche la diagnostica in $PWD/extra186"
