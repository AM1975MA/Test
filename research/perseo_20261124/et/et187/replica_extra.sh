#!/usr/bin/env bash
# L'argomento è la radice della nuova replica (directory che contiene tmp187).
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
src=$(cd "$(dirname "$0")" && pwd)
cd "$1"
test -f tmp187/conti_TR.npz
test -d et182
test "$PWD" != "$(cd "$src/.." && pwd)"
if [[ ! -f et187/incroci.py ]]; then cp "$src/incroci.py" et187/; fi
cmp "$src/incroci.py" et187/incroci.py
python -B et187/incroci.py
sha256sum --quiet --check et186/SHA256SUMS
test -s et187/extra/bande_conto.csv
for f in "$src"/extra/*.csv; do cmp "$f" "et187/extra/$(basename "$f")"; done
if [[ -d "$src/../extra187" ]]; then
 for f in "$src"/../extra187/*.npz; do cmp "$f" "extra187/$(basename "$f")"; done
fi
echo "Incroci verificati"
