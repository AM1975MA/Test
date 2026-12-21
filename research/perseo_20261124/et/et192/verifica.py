from analisi import *
from pathlib import Path
V=O.parent/'revisione'
for f,key in [('esiti','area gruppo mesi nome'),('differenze','area gruppo mesi nome riferimento'),('bande','block area gruppo strategia riferimento metrica')]:
 a,b=[pd.read_csv(x/f'{f}.csv').set_index(key.split()).sort_index() for x in [O,V]]
 assert a.index.is_unique and a.index.equals(b.index)
 dif=(a[b.columns]-b).abs()
 assert dif.notna().all().all() and dif.max().max()<1.e-9
 print(f,len(a),len(b.columns),dif.max().max())
u=pd.read_csv(O/'esiti.csv');b=pd.read_csv(O/'bande.csv')
for line in b.itertuples():
 group=u[(u.area==line.area)&(u.gruppo==line.gruppo)&(u.mesi==34)].set_index('nome')
 val=group[{'CAGR':'cagr','Sortino':'So','Sharpe':'Sh'}[line.metrica]]
 assert abs(val[line.strategia]-val[line.riferimento]-line.d)<1.e-10
assert ((b.lo<=0)&(b.hi>=0)).all()
for m in areas:
 a=np.load(T/f'conti_{m}.npz');p=np.load(T/f'piani_{m}.npz')
 q=np.load(T.parent/f'tmp/prices_{m}.npz');ix=p['ix'];t=p['mesi'][24]
 np.testing.assert_array_equal(p['ids'][:,2],p['ids'][:,3])
 factor=p['lam'][:,(np.searchsorted(ix,np.arange(len(q['dates'])),side='right')-1).clip(min=0)]
 np.testing.assert_allclose(p['D'],p['w'][:,2]+factor[:,:,None]*(p['w'][:,3]-p['w'][:,2]),atol=2e-15,rtol=0)
 assert (p['lam'][:,ix<t]==1.).all()
 pair=p['pair'][:,ix>=t]
 cols=pair[:,:,None,:];rows=(ix[ix>=t,None]-np.arange(64,0,-1))[None,:,:,None]
 z=np.where(q['low_observed'][rows,cols],q['C'][rows,cols],np.nan)
 ret=np.diff(np.log(z),axis=2);ok=np.isfinite(ret).all(axis=3)
 vol=np.nanstd(np.where(ok[:,:,:,None],ret,np.nan),axis=2,ddof=1)
 ratio=np.divide(vol[:,:,1],vol[:,:,0],out=np.zeros_like(vol[:,:,0]),where=vol[:,:,0]>0)
 np.testing.assert_allclose(np.where(ok.sum(2)>=42,np.minimum(1,ratio),0),p['lam'][:,ix>=t],atol=1.e-12,rtol=0)
 print(m,'pesi e revisioni OK')
