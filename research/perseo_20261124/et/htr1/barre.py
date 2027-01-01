from pathlib import Path
import numpy as np,pandas as pd,sys,hashlib,inspect
from zipfile import ZipFile
sys.path.insert(0,'origin/inputs/Perseo_F29/frozen/project/u92')
import bars
bars.MARKETS=('TR',)
bars.INPUT={'xetra':bars.INPUT['xetra']}
cache=Path('base92')
bars.build(Path('../verify'),cache)
with np.load('base92/TR.npz') as z,np.load('base109/TR.npz') as v:
 rows=[]
 for name in ['dates','names']+bars.FIELDS:
  u=z[name];w=v[name]
  np.testing.assert_array_equal(u,w)
  if name in bars.FIELDS:rows.append(dict(campo=name,sedute=len(u),strumenti=u.shape[1],validi=np.isfinite(u).sum(),scarti=0))
pd.DataFrame(rows).to_csv('risultati/barre_TR.csv',index=False)
