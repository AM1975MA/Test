set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
base=$(realpath work)
script=$(realpath f03/dati)
A=$(realpath ../verify/ETF)
mkdir -p origin
cd origin
mkdir -p nuovi donatori rebuild fonti
while read -r h f; do
 test "$f" != 'Perseo_F7_PROMOSSO_20261211(1).zip' || f='Perseo_F7_PROMOSSO_20261211.zip'
 if [[ "$f" = Perseo* ]];then echo "$h  $A/$f" |sha256sum --quiet -c -;ln -sf "$A/$f" "fonti/$f"; fi
done <"$script/fonti.sha256"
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
ln -s donatori archive
ln -s "$base/W19/privato/piani" W19/privato/piani
ln -s "$base/D2" D2
sed "s/^for m in \['TR','USA','EU'\]:/for m in ['TR','EU']:/" "$script/replica_u76.py" >locale76.py
python -B locale76.py nuovi >u76.log 2>&1 & pid1=$!
python -B "$script/replica_locale.py" nuovi >locale.log 2>&1 & pid2=$!
python -B W09/u109.py TR >u109.log 2>&1
bash W09/run_parents.sh
python -B W09/pairs.py full
python -B W09/pairs.py prefix
python -B "$script/replica_f7.py" nuovi
wait "$pid1"
wait "$pid2"
