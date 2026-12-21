"""Audit autonomo dell'archivio privato di ET187. Usa solo NumPy, pandas e libreria standard."""
from pathlib import Path
import numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parents[1];t=ROOT/'tmp187';o=ROOT/'et187/out'
def audit():
 d=pd.read_csv(o/'stime.csv');assert len(d)==306 and (d.ultimoEsito<d.inizio).all() and (d.ultimaOrigine<d.ultimoEsito).all()
 log=pd.read_csv(o/'audit.csv');assert log.conti.sum()==10920 and log.errNAV.max()<1.e-6 and log.errPx.max()<1.e-10 and log.errFee.max()<1.e-8
 for m in ['USA','EU','TR']:
  a=np.load(t/f'conti_{m}.npz');x=a['y'];rs=a['r'];pol=list(a['regole']);k=pol.index
  assert x.shape==(91,10,4,81) and np.isfinite(x).all()
  assert np.array_equal(rs,np.r_[71:101,171:201,271:301,0])
  r=a['nav'];act=a['attivita'];date=pd.DatetimeIndex(a['date']);years=(date[-1]-date[0]).days/365.2425
  np.testing.assert_allclose(x[:,:,0,9],(r[:,:,-1]/r[:,:,0])**(1/years)-1,atol=2.e-12,rtol=0)
  np.testing.assert_allclose(x[:,:,:,9],np.expm1(x[:,:,:,41:75].sum(3)/years),atol=2.e-12,rtol=0)
  np.testing.assert_allclose(x[:,:,0,10],1-(r/np.maximum.accumulate(r,2)).min(2),atol=2.e-12,rtol=0)
  a0=act[:,:,:,0]
  assert not a0[:,0].any()
  for i,s in [(75,a0!=0),(76,a0<0),(77,a0>0),(79,(a0!=0)&(act[:,:,:,1]>0)),(11,act[:,:,:,1]),(14,act[:,:,:,2])]:assert np.array_equal(x[:,:,0,i],s.sum(2))
  for s in a0.reshape(-1,a0.shape[-1]):assert np.all(np.diff(np.flatnonzero(s))>=20)
  flows=np.load(t/f'ordini_{m}.npz');f=flows['fills'];sc=flows['scenario']
  assert len(sc)==len(f)==log[log.area==m].ordini.sum()
  np.testing.assert_allclose(f['fee'],1+np.abs(f['qty']*f['price'])*np.where(sc%2,.003,.0015),rtol=0,atol=1.e-8)
  y=np.load(t/f'iso_{m}.npz');w=np.load(t/f'pred_{m}.npz')
  assert (y['k']<y['h']).all() and ((y['h']-y['k'])<=5).all()
  z=w['flag'];persist=w['pred'][:,:,0]>w['rate'][:,0];d=w['pred'][:,:,1]>0
  assert np.array_equal((z[:,k('R')]<0)&persist&d,z[:,k('RP')]<0)
  assert np.array_equal(z[:,k('C')],np.where(z[:,k('RP')]<0,-1,z[:,k('O')]))
  n=143 if m!='EU' else 133
  j=y['k'][-n:];ix=j-(y['k'][-1]+5-(r.shape[-1]-1))
  assert np.all(ix>=0) and np.all(ix+5<r.shape[-1])
  q=np.stack([r[:,0,ix+i]/r[:,0,ix]-1 for i in range(1,6)],2)
  np.testing.assert_allclose(q.min(2),y['ret'][rs,-n:,0],rtol=0,atol=1.e-12)
  np.testing.assert_allclose(q[:,:,-1],y['ret'][rs,-n:,1],rtol=0,atol=1.e-12)
  assert np.all((a0[:,:,ix]==0)|(np.sign(a0[:,:,ix])==np.sign(z[rs,:,-n:])))
  assert not np.any(a0[:,:,~np.isin(np.arange(a0.shape[-1]),ix)])
  print(m,len(f),'eseguiti',n,'letture')
  if m=='TR':
   assert (a0[:-1,k('C')]<0).sum()==47 and (a0[:-1,k('C')]>0).sum()==535
   assert np.all(x[:-1,k('C'),:,9]<=x[:-1,k('O'),:,9]+1.e-12)
   assert np.count_nonzero(z[rs[:-1],k('RP'),-n:])==50
   assert np.all(y['ret'][rs[:-1],-n:,0][z[rs[:-1],k('RP'),-n:]!=0]>-.03)
   np.testing.assert_allclose(np.median(x[:-1,:,0,9],axis=0)[[0,k('O'),k('P'),k('RP'),k('C')]],np.array([.52293686,.52581219,.52686137,.51919137,.52252504]),atol=1.e-6)
 for base,n in [('conto',34),('previsioni',12)]:
  scores=pd.read_csv(o/f'bande_{base}.csv');assert len(scores)==3*n and (scores.famiglia==n).all()
 print('Controlli completati',log.ordini.sum(),'eseguiti',log.errNAV.max(),'scarto massimo')
if __name__=='__main__':audit()
