set -eu
pids=""
ln -sfn ../../private W08/stati/archives
ln -sfn ../../private W08/u75/lib
ln -sfn ../orig/Perseo_F29 adm/Perseo_F29
cp W08/u75/src/GIORNI* workhist/
(cd adm && python pannelli.py USA EU) & pids="$!"
(cd W08/stati && python prepara.py && python prepara_coda.py)
for pid in $pids;do wait "$pid";done
pids=""
