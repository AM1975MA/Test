"""Solo per rigenerare gli input a partire da ET192 ed ET193."""
from base import *
for m in areas:
 a=np.load(R/f'tmp192/conti_{m}.npz');x=np.load(R/f'tmp193/X_{m}.npz');p=np.load(R/f'tmp/prices_{m}.npz')
 for k in ['giorni','mesi','SC','r']:np.testing.assert_array_equal(a[k],x[k])
 assert list(a['SC'])==scs and list(a['labels'][[0,5,3]])==['UNICA','UNICA+O_7','E0013']
 nav=a['nav'];v=np.stack([nav[:,0],nav[:,5],x['nav'],nav[:,3]],axis=1)
 fs=[]
 for src in [a,x]:
  f=src['fills'];s=src['sizes'];fs.append(np.split(f,np.cumsum(s)[:-1]))
 f=[fs[h][4*(9*j+b) if not h else 4*j] for j in range(91) for h,b in [(0,0),(0,5),(1,0),(0,3)]]
 fills=np.concatenate(f);used=np.unique(fills['id'])
 mask=np.load(R/f'tmp/mask_{m}.npy');assert used.max()<mask.shape[1]
 ok=np.vstack([mask[a['r'][:90]-1][:,used],np.ones(len(used),bool)])
 np.savez_compressed(T/(m+'.npz'),nav=v,mesi=a['mesi'],giorni=a['giorni'],fills=fills,sizes=[len(z) for z in f],used=used,tickers=p['tickers'][used],op=p['O'][:,used],observed=p['observed'][:,used],ok=ok)
 print(m,len(fills),len(used),flush=True)
