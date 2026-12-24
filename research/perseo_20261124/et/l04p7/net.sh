set -e
python p7/neural.py > p7/gradients.txt
pids=()
for m in TR USA EU; do
 n=1; if [ "$m" = TR ]; then n=4; fi
 for ((i=0;i<n;i++)); do
 python p7/neural.py $m $i $n >priv7/$m$i.log 2>&1 & pids+=($!)
 done
done
for pid in "${pids[@]}"; do wait $pid; done
