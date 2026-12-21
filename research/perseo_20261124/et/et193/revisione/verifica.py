import numpy as np,pandas as pd
from pathlib import Path
w=Path('secondo193')
src=Path('tmp193')
tot=pd.read_csv(w/'audit.csv')
om=pd.read_csv(w/'omissioni.csv');om.tipo=om.tipo.map({'avviso':'O_7','difesa':'difese'})
for m in ['TR','USA','EU']:
 fn=src/f'X_{m}.npz'
 n=np.load(fn);v=n['nav'];u=n['y']
 a=np.load(w/f'X_{m}.npz')
 np.testing.assert_array_equal(v,a['nav']);np.testing.assert_array_equal(a['azioni'],n['azioni'])
 e=tot.query('area==@m')
 nr=n['r']
 z=e[['ord34','fee34','stop34','azioni']].to_numpy().reshape(91,4,4)
 err=abs(z-u[...,[11,13,14,75]]).max(axis=(0,1))
 p=pd.read_csv(src/f'episodi_{m}.csv')
 q=om.query("area==@m").merge(p,on=['area','r','tipo','inizio','fine'],validate='one_to_one')
 assert len(q)==len(p)==(om.area==m).sum()
 assert (q.azioni_x==q.azioni_y).all()
 print('OK',m,err,len(q),'omissione',abs(q.G-q.cagr).max())
print('trades',tot.ordini.sum(),'err',tot.erroreNAV.max(),tot.erroreFee.max())
print(pd.read_csv(w/'interazione.csv').query("area=='TR' and gruppo in ['panieri','catalogo'] and mesi==34 and scenario=='base'").to_dict(orient='records'))
