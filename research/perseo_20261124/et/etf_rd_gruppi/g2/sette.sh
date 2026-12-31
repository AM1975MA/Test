#!/bin/bash
set -euo pipefail
A="${1:-data/ETF}"
D=g2priv
mkdir -p $D/s7
unzip -qo "$A/Perseo_F07.zip" 'f07/*.py' -d "$D"
sed -i "s/^G=.*/G=['FULL']/;s/==2048$/==128/" "$D/f07/prova.py"
python $D/f07/prova.py orig $D/s7 TR
python - <<'PY'
import pandas as pd,numpy as np
x=pd.read_csv("sim3/TR_decisioni.csv").query('gruppo=="FULL"').reset_index(drop=True)
pd.testing.assert_frame_equal(x,pd.read_csv('g2priv/s7/TR_decisioni.csv'),check_exact=True)
with np.load('sim3/TR_nav.npz') as z,np.load('g2priv/s7/TR_nav.npz') as a:
    for k in a.files:np.testing.assert_array_equal(a[k],z[k])
PY
