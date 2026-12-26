set -eu
pids=""
for s in full prefix;do
for m in USA EU TR; do python W09/parents.py $s $m >p$s$m.log 2>&1 & pids="$pids $!"; done
for pid in $pids;do wait "$pid";done
pids=""
python W09/parents.py $s >p$s.log 2>&1
done
