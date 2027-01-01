set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for d in storico corretto; do
  mkdir -p "$d"
  ln -s "$PWD/tmp04/r" "$d/r"
  if [ "$d" = storico ];then v=origin/nuovi;else v=varnuova;fi
  ln -s "$PWD/$v" "$d/variante"
  (cd work; for m in TR USA EU; do python -B ../f06/prepara.py ../"$d" ../"$d"/calc "$m";done)
done
