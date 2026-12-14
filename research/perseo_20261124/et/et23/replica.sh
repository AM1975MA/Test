#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
python codice/analisi.py
python codice/estensione.py
python codice/coppia.py
python codice/verifica.py
python codice/passaggio.py
sha256sum -c CALCOLI.sha256
