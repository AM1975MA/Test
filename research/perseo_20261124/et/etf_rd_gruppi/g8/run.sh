#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A="$(cd "${1:?Indicare la cartella degli archivi Perseo}" && pwd)"
P="$PWD"
if [ -e g3priv ] || [ -e g7priv ] || [ -e g8priv/TR_conto.npz ];then
  echo "Usare una cartella pulita con g8/, i quattro programmi storici in g8priv/ e le risposte g8priv/tc/out*.json e g8priv/tcrq/out*.json" >&2
  exit 1
fi
(cd "$A" && sha256sum --quiet -c "$P/g8/ingressi.sha256")
sha256sum --quiet -c g8/storici.sha256
mkdir -p g6priv g5priv g7priv g8priv/fonti out
unzip -qo "$A/Perseo_G4_archivio.zip" 'g4/*'
bash g4/prepara.sh "$A"
for n in 5 6;do unzip -qo "$A/Perseo_G${n}_archivio.zip" "g$n/*";done
unzip -qo "$A/Perseo_F13.zip" 'f13/*' -d g7priv
unzip -qo "$A/Perseo_G7_archivio.zip" 'g7/*' 'g7priv/*_libro.npz' 'g7priv/*_piani.npz' 'g7priv/*_stress.npz'
grep -E '_(libro|piani|stress)\.npz$' g7/percorsi.sha256 | sha256sum --quiet -c -
ln -s "$A" g8priv/fonti/ETF
unzip -qo "$A/Perseo_ET182.zip" 'et182/*.py' 'et182/*.cpp' -d g8priv
unzip -qo "$A/Perseo_ET12_ET14_Ricerca.zip" 'et12/dati/piani.csv' -d g8priv
for p in origine sede cambio stima valuta scenari diagnosi robusto attribuisci orizzonti liquido segnale anni grafico; do
  echo "$p"
  python3 "g8/$p.py"
done
python3 g8/controllotc.py export
sha256sum --quiet -c g8/tc.sha256
python3 g8/controllotc.py compare
python3 g8/controllorq.py export
sha256sum --quiet -c g8/tcrq.sha256
python3 g8/controllorq.py compare
python3 g8/collaudo.py
sha256sum --quiet -c g8/tabelle.sha256
echo 'Tutte le tabelle economiche coincidono'
