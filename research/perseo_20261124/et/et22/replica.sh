#!/bin/sh
set -eu
if [ "$#" -gt 0 ]; then
    ET21=$(cd "$1" && pwd)
fi
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p risultati
if [ -n "${ET21:-}" ]; then
    python3 -B codice/prepara22.py "$ET21"
    python3 -B revisione/revisione.py "$ET21" revisione
fi
sha256sum --quiet -c DERIVATI.sha256
for step in stima22 valuta22 controllo22b registro22 verifica22; do
    python3 -B "codice/$step.py"
done
python3 -B codice/rapporto22.py
if command -v node >/dev/null 2>&1; then node codice/verifica_html.js; fi
