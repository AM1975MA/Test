set -eu
pids=""
cd W08/stati
for m in USA EU TR;do python -W ignore ../../W09/native.py "$m" >../../n$m.log 2>&1 & pids="$pids $!"; done
for pid in $pids;do wait "$pid";done
pids=""
