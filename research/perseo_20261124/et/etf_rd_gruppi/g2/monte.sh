#!/bin/bash
# Dopo G1. Solo TR FULL. Tutte le asserzioni sui valori restano attive.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A="${1:-data/ETF}"
D=g2priv
mkdir -p $D/{s8,s9,s10,s11,s12,s13,s13r}
echo "98e85aa6b095ef436bd48f5a8d0294d30ac0b8bc836e2f1fd69f9658233340ba  $A/Perseo_F02.zip"|sha256sum -c -
unzip -qo "$A/Perseo_F02.zip" 'F02/privato/pred_FULL_TR.npz' -d tmp8/data
unzip -qo "$A/Perseo_F07.zip" "sim3/TR_decisioni.csv"
unzip -qo "$A/Perseo_F06.zip" 'run/TR_rischionav.npz' 'run/TR_rischioordini.npz' -d orig
for n in 08 09 10; do
 unzip -qo "$A/Perseo_F$n.zip" "f$n/*.py" -d "$D"
 sed -i "s/^G=.*/G=['FULL']/;s/==1152$/==72/;s/==1408$/==88/" "$D/f$n/"*.py
done
bash g2/sette.sh "$A"
cp sim8/TR_mercato.npz $D/s8/
python $D/f08/apprendi.py tmp8/data $D/s8 TR
python $D/f08/conto.py orig $D/s8 TR
python $D/f09/memorie.py tmp8/data $D/s8 $D/s9 TR
python $D/f09/conto.py orig $D/s7 $D/s8 $D/s9 TR
python $D/f10/settimane.py $D/s7 $D/s10 TR
python $D/f10/conto.py orig $D/s7 $D/s8 $D/s9 $D/s10 TR
R=gpriv/rep
python $R/f11/ranking.py tmp8/data $D/s8 $D/s11 TR
python $R/f11/settimane.py tmp8/data $D/s7 $D/s10 $D/s11 TR
python $R/f11/conto.py orig $D/s7 $D/s8 $D/s9 $D/s10 $D/s11 TR
python $R/f12/ranking.py tmp8/data $D/s8 $D/s11 $D/s12 TR
python $R/f12/conto.py orig $D/s7 $D/s8 $D/s11 $D/s12 TR
python $R/f13/segnali.py $D/s7 $D/s11 $D/s13 TR
python $R/f13/rientro.py orig $D/s7 $D/s8 $D/s11 $D/s12 $D/s13 $D/s13r TR
python g2/riscontro.py "$A"
