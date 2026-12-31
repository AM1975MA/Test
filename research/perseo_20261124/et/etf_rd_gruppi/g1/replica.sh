#!/bin/bash
# Dalla radice F26 con gli ingressi estratti. Cambia solo il numero dei gruppi.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A="${1:-data/ETF}"
D=gpriv/rep
P="$PWD"
mkdir -p "$D"
(cd "$A" && sha256sum --quiet -c "$P/g1/files.sha256")
for n in 09 10; do
  unzip -qo "$A/Perseo_F$n.zip" "sim${n#0}/TR_piani.npz" "sim${n#0}/TR_nav.npz" -d "$D"
done
for n in 11 12 13; do
  tag=$n
  if [ "$n" = "13" ]; then tag=13r; fi
  unzip -qo "$A/Perseo_F$n.zip" "f$n/*.py" "sim$tag/TR_ordini.npz" "sim$tag/TR_nav.npz" "sim$tag/TR_piani.npz" -d "$D"
  sed -i "s/^G=.*/G=['FULL']/" "$D/f$n/criteri.py"
  sed -i 's/128)\*len(new)/8)*len(new)/g;s/128\*len(new)/8*len(new)/g' "$D/f$n/conto.py"
done
sed -i 's/128\*len(new)/8*len(new)/g' "$D/f13/rientro.py"
unzip -qo "$A/Perseo_F11_stime.zip" 'sim11/TR_FULL_fit.npz' -d "$D"
unzip -qo "$A/Perseo_F11.zip" 'sim11/TR_settimane.csv' -d "$D"
for n in 12 13; do unzip -qo "$A/Perseo_F$n.zip" "sim$n/TR_FULL_fit.npz" -d "$D";done
mkdir -p "$D"/{r11,r12,r13}
cp "$D"/sim11/TR_{FULL_fit.npz,settimane.csv} "$D/r11"
cp "$D"/sim12/TR_FULL_fit.npz "$D/r12"
python3 "$D/f11/conto.py" orig sim3 sim8 "$D/sim9" "$D/sim10" "$D/r11" TR
python3 "$D/f12/conto.py" orig sim3 sim8 "$D/r11" "$D/r12" TR
python3 "$D/f13/rientro.py" orig sim3 sim8 "$D/r11" "$D/r12" "$D/sim13" "$D/r13" TR
python3 g1/riconcilia.py
