#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
P="$PWD"
A="$(cd "${1:?Indicare la cartella degli 18 archivi privati}" && pwd)"
if [ -e g6priv ] || [ -e g5priv ]; then
  echo "Usare una cartella di calcolo pulita contenente solo g7/" >&2
  exit 1
fi
(cd "$A" && sha256sum --quiet -c "$P/g7/ingressi.sha256")
mkdir -p g6priv g5priv out
unzip -qo "$A/Perseo_G4_archivio.zip" 'g4/*'
bash g4/prepara.sh "$A"
unzip -qo "$A/Perseo_G5_archivio.zip" 'g5/*' 'g5priv/*_FULL_G5E.npz' 'g5priv/*_FULL_G5F.npz' 'g5priv/panieri.tar.zst' 'g5priv/percorsi.sha256'
tar --zstd -xf g5priv/panieri.tar.zst --wildcards 'g5priv/*_G5E.npz' 'g5priv/*_G5F.npz'
grep -E '_G5(E|F)\.npz$' g5priv/percorsi.sha256 | sha256sum --quiet -c -
unzip -qo "$A/Perseo_F13.zip" 'sim13r/*_decisioni.csv' -d g6priv
unzip -qo "$A/Perseo_G6_archivio.zip" 'g6/*' 'g6priv/percorsi.tar.zst' 'g6priv/percorsi.sha256'
tar --zstd -xf g6priv/percorsi.tar.zst --wildcards 'g6priv/*_B.npz'
grep -E '_B\.npz$' g6priv/percorsi.sha256 | sha256sum --quiet -c -
mkdir -p data g7priv/{ref,sim11,sim12,sim13,fresh8,fonti}
ln -s "$A" data/ETF
ln -s "$A" g7priv/fonti/ETF
for r in 11 12; do unzip -qo "$A/Perseo_F$r.zip" "f$r/*" -d g7priv;done
unzip -qo "$A/Perseo_F13.zip" 'f13/*' -d g7priv
unzip -qo "$A/Perseo_F10.zip" 'f10/*' 'sim10/*_settimane.csv' 'sim10/*_piani.npz' 'sim10/*_nav.npz' -d g7priv
unzip -qo "$A/Perseo_F07.zip" 'sim3/*_nav.npz' 'sim3/*_decisioni.csv' -d g7priv
unzip -qo "$A/Perseo_F11_stime.zip" 'sim11/*_fit.npz' -d g7priv/ref
unzip -qo "$A/Perseo_F09.zip" 'f09/*' 'sim9/*_piani.npz' -d g7priv
unzip -qo "$A/Perseo_F08.zip" 'f08/*' 'sim8/*_fit.npz' 'sim8/*_nav.npz' -d g7priv
unzip -qo "$A/Perseo_F02.zip" 'F02/privato/pred*' -d tmp8/data
for f in sim8/*_mercato.npz;do ln -s "$(realpath "$f")" g7priv/sim8/; ln -s "$(realpath "$f")" g7priv/fresh8/;done
python3 g7priv/f08/apprendi.py tmp8/data g7priv/fresh8 
python3 g7priv/f09/memorie.py tmp8/data g7priv/sim8 g7priv/sim9
python3 g7priv/f11/settimane.py tmp8/data g7priv/sim3 g7priv/sim10 g7priv/sim11
python3 g7priv/f12/ranking.py tmp8/data sim8 g7priv/ref/sim11 g7priv/sim12
for p in filiera conti7 prezzi capienza ordini lati contrasto grafico collaudo; do
  echo "$p"
  python3 "g7/$p.py"
done
python3 g7/controllotc.py export
if [ -f "$A/Perseo_G7_archivio.zip" ];then
  unzip -qo "$A/Perseo_G7_archivio.zip" 'g7priv/tc/out*.json'
  sha256sum --quiet -c g7/tc.sha256
  python3 g7/controllotc.py compare
else
  echo "Mancano le risposte storiche TradingCalc. Controllo esterno non ripetuto."
fi
sha256sum --quiet -c g7/tabelle.sha256
echo 'Tutte le tabelle economiche coincidono'
