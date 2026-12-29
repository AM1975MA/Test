#!/usr/bin/env bash
# Avviare in una cartella di lavoro vuota. Argomenti: radice degli ZIP e radice F03 preparata.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
script=$(realpath "$(dirname "$0")")
store=$(realpath "$1")
base=$(realpath "$2")
test -z "$(ls -A)"
mkdir fonti donatori rebuild nuovi
while read -r hash file; do
  path=$(find "$store" -type f -name "$file" -print -quit)
  test -n "$path"
  ln -s "$path" "fonti/$file"
done <"$script/fonti.sha256"
(cd fonti && sha256sum --quiet -c "$script/fonti.sha256")
for name in W09 W10; do unzip -qo "fonti/Perseo_$name.zip" "$name/*"; done
unzip -qo fonti/Perseo_W06.zip 'W06/ingressi/*'
unzip -qo fonti/Perseo_W07.zip 'scores/output/locali.csv.gz' 'scores/output/*_score.csv.gz' 'adm/*' 'usa/results/usa.csv.gz'
unzip -qo fonti/Perseo_W17.zip 'W17/privato/universo.csv'
unzip -qo fonti/Perseo_W19.zip 'W19/piani.py' 'W19/privato/universi.npz'
unzip -qo fonti/Perseo_W23.zip 'W23/privato/*_s11.npz' 'W23/privato/distanze/*_I.npz'
unzip -qo fonti/Perseo_EQ14.zip 'tmp12/*109.csv'
unzip -qo fonti/Perseo_ET12_ET14_Ricerca.zip 'et12/dati/piani.csv'
unzip -qo fonti/Perseo_M4*.zip 'm4.py' 'results/predictions_*_full.pkl' -d m4
unzip -qo fonti/Perseo_F29_Ricerca.zip -d inputs
unzip -qo fonti/Perseo_F7*.zip 'project/*' 'm6/*' 'm5/*' 'f7/*' -d inputs/Perseo_F29/frozen
ln -s inputs orig
for file in fonti/{OLC*,EU_Original*}; do ln -s "$(realpath "$file")" "donatori/$(basename "$file")"; done
ln -s donatori archive
ln -s "$base/W19/privato/piani" W19/privato/piani
ln -s "$base/D2" D2
python3 -B "$script/replica_u76.py" nuovi
for area in TR USA EU; do python3 -B W09/u109.py "$area"; done
bash W09/run_parents.sh
python3 -B W09/pairs.py full
python3 -B W09/pairs.py prefix
python3 -B "$script/replica_f7.py" nuovi
python3 -B "$script/replica_locale.py" nuovi
python3 -B "$script/calendario.py" nuovi
for file in "$script"/*.csv; do [[ "$file" == */u47.csv ]] && continue; cmp "$file" "nuovi/$(basename "$file")"; done
