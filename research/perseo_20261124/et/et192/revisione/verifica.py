import numpy as np,pandas as pd
from pathlib import Path
w=Path('et192/revisione')
tot=pd.read_csv(w/'eseguiti.csv')
for m in ['TR','USA','EU']:
 fn=Path('tmp192')/f'conti_{m}.npz'
 if not fn.exists(): print('waiting',m);continue
 n=np.load(fn);v=n['nav'][:,7:];u=n['y'][:,7:]
 a=np.load(w/f'CD_{m}.npz')
 np.testing.assert_array_equal(v,a['nav'])
 e=tot.query('area==@m')
 nr=n['r']
 for j,key in enumerate(['C','D']):
  g=e[e.k==key].set_index(['r','scenario']).loc[pd.MultiIndex.from_product([nr,n['SC']])]
  z=g[['orders','fees','stops']].to_numpy().reshape(91,4,3)
  err=abs(z-u[:,j,:][:,:,[11,13,14]]).max(axis=(0,1)); print('OK',m,key,err)

