#!/usr/bin/env bash
# HTR1. Dalla cartella del codice con ../verify/ETF e ../verify/OLC108*.zip.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
cd "$(dirname "$0")"
test ! -e work
S=$PWD
(cd ../verify && sha256sum --quiet -c "$S/ingressi.sha256")
mkdir -p work output risultati privati
A=$(realpath ../verify/ETF)
unzip -q "$A/Perseo_F03.zip" 'f03/*'
unzip -q "$A/Perseo_F04.zip" 'f04/*' privato/piani_ricalibrati.csv
unzip -q "$A/Perseo_F05.zip" 'f05/*' 'tmp04/*'
unzip -q "$A/Perseo_F06.zip" 'f06/*' 'run/TR_piani.npz'
unzip -q "$A/Perseo_F06.zip" 'work/W31/privato/distanze/FULL_I.npz' -d base6
unzip -q "$A/Perseo_F08.zip" f08/mercato.py
unzip -q "$A/Perseo_G7_archivio.zip" 'g7/*' 'g7priv/TR_FULL*' 'g7priv/TR_*Z_ordini*' 'g7priv/TR_stress.npz'
unzip -p "$A/Perseo_G3_archivio.zip" g3/rapido.cpp > rapido.cpp
unzip -q "$A/Perseo_EQ17_dati.zip" 'controlli/*.csv' 'cache/ft/*_full.csv.gz'
sed '/^python3 attribuzione.py/,$d' f03/prepara.sh >f03/setup_h.sh
(cd work && bash ../f03/setup_h.sh "$A" && sed -n 's|  work/|  |p' ../f05/fonti.sha256 |sha256sum --quiet -c -)
bash origine.sh
ln -s "$PWD/work/conto_TR" origin/inputs/conto_TR
ln -s "$PWD/origin/inputs/Perseo_F29/frozen/corrette" base109
python -B barre.py
python -B f04/tempi/prefissi.py origin work ../verify risultati TR
python -B f04/tempi/sedute.py origin work ../verify risultati
python -B origine.py
(cd origin && python -B ../f04/calendario.py ../varnuova ../privato/piani_ricalibrati.csv)
(cd work; for m in TR USA EU; do python -B ../f06/prepara.py ../tmp04 ../ricalcolo "$m";done)
bash piani.sh
python -B confronto.py
python -B f08/mercato.py origin/inputs . sim8 TR
python -B conto.py
python -B verifica.py
python -B supplemento.py
if [[ -f risultati.sha256 ]]; then sha256sum --quiet -c risultati.sha256; fi
