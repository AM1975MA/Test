set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
{ echo 'from pathlib import Path
import numpy as np,pandas as pd
R=Path("W06")';sed -n '/^aud=\[\];reg=\[\]/,$p' W02/verifiche.py; }|python
unzip -oq input/ETF/Perseo_W05.zip 'W05/*/segnali.npz' 'W05/*/audit_interno.csv.gz' 'W05/sintesi.csv' 'W05/*/decisioni.csv.gz'
sed '/ inn=pd.read_csv/,$d' W05/fonti.py >W06/fonti.py
echo ' print(m,first,len(d)-1-first,rounding)' >>W06/fonti.py
python W06/fonti.py
cd D2
python inputs/Perseo_F29/frozen/regenerate_f7.py
