#!/usr/bin/env bash
# L'argomento è la radice della nuova replica (directory che contiene tmp187).
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
src=$(cd "$(dirname "$0")" && pwd)
cd "$1"
test -f tmp187/conti_TR.npz
test -d et182
test "$PWD" != "$(cd "$src/.." && pwd)"
if [[ ! -f et187/orizzonte.py ]]; then cp "$src/orizzonte.py" et187/; fi
cmp "$src/orizzonte.py" et187/orizzonte.py
python -B et187/orizzonte.py
sha256sum --quiet --check et186/SHA256SUMS
test -s et187/tempo/bande_conto.csv
for f in "$src"/tempo/*.csv; do cmp "$f" "et187/tempo/$(basename "$f")"; done
if [[ -d "$src/../tempo187" ]]; then
 for f in "$src"/../tempo187/*.npz; do cmp "$f" "tempo187/$(basename "$f")"; done
fi
echo "Calendario verificato"
