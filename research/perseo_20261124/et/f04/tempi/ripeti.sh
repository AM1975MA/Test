#!/usr/bin/env bash
# Da una cartella vuota con dati F03, griglie F03, deposito fonti aggiuntive e archivio Q.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
script=$(realpath "$(dirname "$0")")
dati=$(realpath "$1")
base=$(realpath "$2")
archivi=$(realpath "$3")
q=$(realpath "$4")
test -z "$(ls -A)"
mkdir fonti risultati
while read -r hash file; do
  if [[ "$file" == Perseo_Q_Ricerca_20261213.zip ]]; then
    path=$q
  else
    path=$(find "$archivi" -name "$file" -print -quit)
  fi
  test -n "$path" && test -f "$path"
  ln -s "$path" "fonti/$file"
done <"$script/fonti.sha256"
(cd fonti && sha256sum --quiet -c "$script/fonti.sha256")
cmp "$dati/et12/dati/piani.csv" "$base/D2/et12/dati/piani.csv"
run() {
  local parte=$1
  shift
  echo "Esecuzione $parte $*"
  python3 -B "$script/$parte.py" "$dati" "$base" fonti risultati "$@"
}
run barre
run listino
run divisioni
run rischio
run sedute
run s11
run revisioni
run sensibilita
run metafisse
for m in EU USA TR; do run prefissi "$m"; done
run f7
run orari "$q"
for file in "$script"/*.csv; do
  [[ "$file" == */copertura_proposte.csv ]] && continue
  cmp "$file" "risultati/$(basename "$file")"
done
