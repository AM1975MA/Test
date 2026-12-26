set -eu
cd W08/stati
for m in USA EU TR;do python -W ignore ../../W09/native.py "$m" >../../n$m.log 2>&1 & done
wait
