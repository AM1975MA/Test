#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH="$PWD/x3"
for n in tc01 tc02 tc03 tc04 tc05 tc06; do
  test -s "private/${n}_out.json"
  python3 "tc/$n.py" prepare
  python3 - "$n" <<'PY'
import hashlib,csv,sys,json,pathlib
n=sys.argv[1]
requests=json.load(open('private/'+n+'_map.json'))
expected={i['id']:i['sha256'] for i in csv.DictReader(open('tc/results/'+n+'_audit.csv'))}
assert expected=={i:hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest() for i,f in requests.items()},n
PY
  python3 "tc/$n.py" finish
done
python3 tc/tc07.py
python3 tc/tc08.py
python3 tc/tc08v.py
