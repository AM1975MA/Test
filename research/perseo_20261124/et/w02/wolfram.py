"""Rigenera gli input Wolfram dalle simulazioni. Controlla che coincidano con quelli impiegati."""
import pandas as pd,numpy as np
from pathlib import Path
w=Path('W02')
for name in ['confronto','stop']:
 a=pd.read_csv(w/('mesi.csv' if name=='confronto' else 'ua_mesi.csv'),float_precision='round_trip').query("scenario=='base'")
 if name=='confronto':
  x=[a[(a.area==m)&(a.variante==k)].log.values for m in ['TR','USA','EU'] for k in ['N','NR','M']]
 else:
  x=[a[(a.variante==k)&(a.modello==m)].log.values for k in ['N','NR','R'] for m in ['U-A','UNICA']]
 b=str(np.rint(np.array(x)*1e11).astype('int64').tolist()).replace('[','{').replace(']','}')
 src=(w/(name+'_schema.wl')).read_text().replace('LOG_INPUT',b)
 dest=w/(name+'.wl')
 if dest.exists():assert dest.read_text()==src
 else:dest.write_text(src)
 print(name,len(x),len(x[0]))
