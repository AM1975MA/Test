"""Audit indipendente dagli input ET185, eseguibile anche nel solo archivio ET186."""
from pathlib import Path
import numpy as np,pandas as pd
root=Path(__file__).resolve().parents[1];t=root/'tmp186';o=root/'et186/out'
v=np.r_[71:101,171:201,271:301];f=np.load(t/'conti.npz');x=f['y'];pol=list(f['pol']);idx=pol.index
assert x.shape==(301,3,18,4,81) and np.isfinite(x).all()
s=pd.read_csv(o/'stime.csv');assert len(s)==324 and (s.ultimoEsito<s.inizio).all()
assert np.array_equal(x[:,2,0],x[:,2,1]) and np.array_equal(x[:,2,1],x[:,2,2])
for j,m in enumerate(['USA','EU','TR']):
 e=pd.read_csv(o/f'calendario_{m}.csv');ev=e[e.primario];n=ev.piano.sum()
 assert ev.mensile.sum()==34 and n==(43 if j==2 else 34)
 assert (ev.chiusura<ev.lettura).all() and (ev.pianoAttivo<=ev.lettura).all()
 a=np.load(t/f'percorsi_{m}.npz');nav=a['nav'];act=a['attivita'];dates=a['dates']
 y=np.load(t/f'input_{m}.npz');p=np.load(t/f'pred_{m}.npz');u=x[:,j,:,0]
 assert np.all(y['w'][:,4,-n:]==1/3)
 assert np.all(y['id'][:,ev.index]==y['id'][:,ev.ultimo])
 assert np.all(pd.to_datetime(dates).is_monotonic_increasing)
 span=pd.Timestamp(str(dates[-1]))-pd.Timestamp(str(dates[0]))
 np.testing.assert_allclose(u[:,:,9],(nav[:,:,-1]/nav[:,:,0])**(365.2425/span.days)-1,rtol=0,atol=2.e-12)
 np.testing.assert_allclose(u[:,:,10],1-(nav/np.maximum.accumulate(nav,2)).min(2),rtol=0,atol=2.e-12)
 np.testing.assert_allclose(np.log(nav[:,:,-1]/nav[:,:,0]),u[:,:,41:75].sum(2),rtol=0,atol=2.e-12)
 ix=np.searchsorted(dates,ev.lettura)
 assert (dates[ix]==ev.lettura).all()
 ii=ix[ev.osservabile]
 low=np.minimum.reduce([nav[:,0,ii+k] for k in range(1,6)])/nav[:,0,ii]-1
 assert np.array_equal(low<=-.03,y['Y'][:,ev.index[ev.osservabile],0])
 for k in [0,1]:
  r=y['returns'][:,ev.index,k];b=y['returns'][:,ev.index,1-k];out=y['Y'][:,ev.index,k+1];ok=np.isfinite(out)
  assert np.array_equal(((r>0)&(r-b>=.03))[ok],out[ok])
 ac=act[:,:,:,0];on=ac!=0
 for i,test in [(75,ac<0),(76,ac>0),(78,on&(act[:,:,:,1]>0)),(80,act[:,:,:,1]>0)]:assert np.array_equal(test.sum(2),u[:,:,i])
 assert np.array_equal(on[:,:,ix[ev.extra]].sum(2),u[:,:,77])
 assert np.array_equal(act[:,:,:,1].sum(2),u[:,:,11])
 assert np.array_equal(act[:,:,:,2].sum(2),u[:,:,14])
 assert not on[:,:,~np.isin(np.arange(on.shape[-1]),ix)].any()
 assert not on[:,idx('M'),ix[~ev.mensile]].any() and not on[:,idx('PIANI'),ix[~ev.piano]].any()
 assert not on[:,[idx(k) for k in ['DIN','E14','UNICA','R3']]].any()
 for v0 in on.reshape(-1,on.shape[-1]):assert (np.diff(np.flatnonzero(v0))>=20).all()
 flag=p['hits'][:,ev.index];side=p['sides'][:,ev.index];pair=y['id'][:,ev.index]
 want=np.where(flag[:,:,0],-1,np.where(side==0,0,np.where(side==1,pair[:,:,0]+1,pair[:,:,1]+1)))
 a0=ac[:,idx('W')][:,ix];valid=a0!=0
 assert np.array_equal(want[valid],a0[valid])
 assert (want!=0).sum()==u[:,idx('W'),79].sum()
 assert np.array_equal(u[v,:,11],act[v,:,:,1].sum(2))
 print(m,'date, conti W, interventi, fuori piano',len(ev),len(v),valid[v].sum(),valid[v][:,ev.extra].sum())
 if m=='TR':
  assert valid[v].sum()==960 and valid[v][:,ev.extra].sum()==832
  assert abs(np.median(u[v,idx('W'),9])-.512161)<.00001
  assert ((u[v,idx('W'),9]-u[v,0,9])>0).sum()==19
  assert np.array_equal(nav[:,0],nav[:,1]) and np.array_equal(nav[:,0],nav[:,2])
  assert not np.any(on[:,idx('OCCASIONE')]&(ac[:,idx('OCCASIONE')]<0))
  assert ((a0[v]!=0).any(0)).sum()==49
  print('Date esempio, rendimento primo, secondo, DIN, W, azione')
  for tag in ['2025-04-14','2026-01-12','2026-01-19']:
   i=ev.index[ev.lettura==tag][0];k=np.where(dates==tag)[0][0]
   print(tag,*y['returns'][0,i,:2],*(nav[0,[0,idx('W')],k+5]/nav[0,[0,idx('W')],k]-1),ac[0,idx('W'),k])
for stem,count in [('bande_previsioni',12),('bande_33mesi',12),('bande_conto',34)]:
 b=pd.read_csv(o/(stem+'.csv'));assert len(b)==count*3
 assert (b.famiglia==count).all()
a=pd.read_csv(o/'audit.csv');assert a.conti.sum()==30996 and a.errNAV.max()<1.e-6 and a.errFee.max()<1.e-8 and a.errPx.max()<1.e-10
print('Audit OK',int(a.ordini.sum()),'eseguiti',a.errNAV.max(),'scarto massimo')
