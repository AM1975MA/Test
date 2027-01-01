#!/usr/bin/env bash
# Da una copia privata con ht2/ e verify/ allo stesso livello.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
test ! -e ../ht
sha256sum --quiet -c ingressi.sha256
A=$(realpath ../verify/ETF)
mkdir -p ../ht/{work,origin/inputs,sim8,ricalcolo} privati/tc out
(cd ../ht
unzip -q "$A/Perseo_HTR1.zip" privati/Z_1_10.csv risultati/smobilizzo.csv
unzip -q "$A/Perseo_W17.zip" W17/privato/universo.csv -d origin
unzip -q "$A/Perseo_W09.zip" W09/fonti.sha256 W09/TR_MOMENTUM_2020.csv W09/TR_U75.csv -d origin
unzip -q "$A/Perseo_W31.zip" 'W31/privato/distanze/*_I.npz' -d work
unzip -q "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d work
unzip -q "$A/Perseo_EQ17_dati.zip" controlli/rettifiche.csv
unzip -q "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*.npz' -d origin/inputs
unzip -q "$A/Perseo_F7_PROMOSSO_20261211.zip" project/u90/risultati/ORDINI_TR.csv.gz -d origin/inputs/Perseo_F29/frozen
unzip -q "$A/Perseo_F08.zip" f08/mercato.py
unzip -p "$A/Perseo_G3_archivio.zip" g3/rapido.cpp > rapido.cpp
unzip -q "$A/Perseo_F06.zip" 'run/*_piani.npz'
for m in TR USA EU; do ln -s "../run/${m}_piani.npz" "ricalcolo/${m}_piani.npz";done
ln -s origin/inputs/Perseo_F29/frozen/corrette base109
ln -s ../../work/conto_TR origin/inputs/conto_TR
python -B f08/mercato.py origin/inputs . sim8 TR)
bash prepara.sh
for n in fonti avvio base prove serie liquida avvio_pari pari_uscita prefissi tc tc_pari; do
 echo "$n"
 python -B "$n.py"
done
if test -f risultati.sha256;then sha256sum --quiet -c risultati.sha256;fi
