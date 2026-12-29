#!/usr/bin/env bash
# Da una directory vuota, indicare radice degli ZIP storici e ZIP U47 originale.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
script=$(realpath "$(dirname "$0")")
store=$(realpath "$1")
u47=$(realpath "$2")
test -z "$(ls -A)"
w08=$(find "$store" -type f -name Perseo_W08.zip -print -quit)
w09=$(find "$store" -type f -name Perseo_W09.zip -print -quit)
printf '%s  %s\n' aaeab3daf9d97c0b265c1786194941c37b073159c4912875456d85bbc79e96f3 "$w09" \
 b00cece9c38d1388d8bb9dcf5e177ad5992b06c5d960486b4a80fc16568a7dac "$w08" \
 f3ca96bd03436758aa36dd928f1f39db8117695d4d1cb2b44fc7b408da1abccc "$u47" | sha256sum --quiet -c -
unzip -qo "$w08" 'W08/*'
unzip -qo "$w09" 'W09/native.py'
mkdir nuovi
cd W08/stati
unzip -qo "$u47" 'u47_robustezza/*'
(cd u47_robustezza && sha256sum --quiet -c MANIFEST_SHA256.txt)
# Le prime 15 righe identificano gli ZIP necessari a U45, U46 e al controllo U47.
# Il resto dell'elenco riguarda i confronti e la ricostruzione delle date successive.
head -15 fonti.sha256 >f03.sha256
while read -r hash path; do
  file=$(find "$store" -type f -name "$(basename "$path")" -print -quit)
  test -n "$file"
  mkdir -p "$(dirname "$path")"
  ln -s "$file" "$path"
done < f03.sha256
sha256sum --quiet -c f03.sha256
sed "s/Path('fonti.sha256')/Path('f03.sha256')/" prepara.py >prepara47.py
python3 -B prepara47.py
for m in TR USA EU; do python3 -B "$script/verifica47.py" "$m" ../../nuovi; done
cd ../../nuovi
{ head -1 u47_TR.csv; tail -q -n+2 u47_{TR,USA,EU}.csv; } >u47.csv
cmp u47.csv "$script/u47.csv"
