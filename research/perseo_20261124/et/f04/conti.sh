#!/usr/bin/env bash
# Usare una directory vuota. Argomenti radice conti F03, radice dati F03, CSV privato, radice W21-N.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
P=$(realpath "$(dirname "$0")")
R=$(realpath "$1")
D=$(realpath "$2")
V=$(realpath "$3")
N=$(realpath "$4")
T=$PWD
test -z "$(ls -A)"
mkdir -p tmp04/vcal f04
(cd "$D";python3 "$P/calendario.py" "$T/tmp04/variante" "$V")
for k in base conti rev1 rev2;do
 mkdir "tmp04/$k"
 (cd "tmp04/$k"
 for sub in D2 W10 W19 W20 W23 W28 W29 W31 rebuild conto_TR prenota.py prenotazione.csv;do ln -s "$R/$sub" .;done
 cp "$R"/{attribuzione.py,f03.py,inferenza.py} "$P/ritardo.py" .
 lag=1; v=()
 if [[ "$k" = conti || "$k" = rev2 ]];then lag=2;fi
 if [[ "$k" = rev* ]];then v=(../variante);fi
 for m in TR USA EU;do python3 ritardo.py "$m" "$lag" "${v[@]}";done
 python3 inferenza.py)
done
bash "$P/revisione/replica.sh" "$R/esiti" tmp04/base tmp04/conti "$P/../f03/README.md" "$N" f04/revisione
for j in 1 2;do
 for m in TR USA EU;do python3 "$P/revisione/conti.py" tmp04/rev$j tmp04/vcal "$j" "$m";done
 python3 "$P/revisione/bande.py" tmp04/rev$j tmp04/vcal "$j"
 root=base; if [ "$j" = 2 ];then root=conti;fi
 (cd tmp04/base;PYTHONPATH=$PWD python3 "$P/minimi.py" ../variante ../$root/esiti ../rev$j/esiti ../vcal "$j")
done
python3 "$P/revisione/estremi.py" tmp04/rev1 tmp04/rev2 tmp04/vcal
python3 "$P/sintesi.py" tmp04 f04
for f in sintesi controlli impatto;do cmp "$P/$f.csv" "f04/$f.csv";done
