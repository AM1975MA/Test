"""Controlli autonomi dell'archivio privato e riscontro degli aggregati senza le quotazioni originarie."""
from misure import *
from flussi import read,blocks
import zstandard as zstd
def verify():
 total=0;nc=0
 dtype=np.dtype([('day','<u2'),('id','<u2'),('qty','<f8'),('price','<f8'),('fee','<f8'),('stop','u1')])
 for m in ['TR','USA','EU']:
  z=np.load(P/f'percorsi_{m}.npz');nn=z['nav'];origin=z['orig'];orders=z['orders'];idx=z['months'];first=idx[24];data=z['dates'].astype('datetime64[D]')
  assert nn.shape==(91,6,4,len(data)) and len(orders)==z['sizes'].sum()
  assert z['r'][-1]==0 and len(set(z['r']))==91
  np.testing.assert_allclose(np.diff(np.log(nn[...,idx]),axis=-1),origin[...,17:75],rtol=0,atol=1.e-12)
  np.testing.assert_allclose(np.log(nn[:,:,0,-1]/nn[:,:,0,first]),z['contrib'].sum(-1),rtol=0,atol=1.e-10)
  for start,col in [(idx[0],0),(first,9)]:
   v=nn[...,start:]
   length=int((data[-1]-data[start]).astype(int))/365.2425
   np.testing.assert_allclose((v[...,-1]/v[...,0])**(1/length)-1,origin[...,col],atol=1.e-12,rtol=0)
   np.testing.assert_allclose((1-v/np.maximum.accumulate(v,axis=-1)).max(-1),origin[...,col+1],atol=1.e-12,rtol=0)
  counts=pd.read_csv(OUT/f'audit_{m}.csv').set_index('prova')
  cut=pd.read_csv(P/f'esclusioni_{m}.csv.gz')
  assert counts.loc['origine','ordini']==len(orders)
  nt=0
  for r,b in zip(cut.itertuples(),read(m),strict=True):
   f=np.frombuffer(b,dtype=dtype);nt+=len(f)
   assert r.ordini==(f['day']>=first).sum()
   assert abs(r.spese-f['fee'][f['day']>=first].sum())<1.e-7
  assert nt+len(orders)==counts.ordini.sum() and len(cut)+nn.shape[0]*24==counts.percorsi.sum()
  nc+=counts.percorsi.sum();total+=counts.ordini.sum()
  s=pd.read_csv(OUT/f'selezione_{m}.csv');assert np.all(s.resistono<=s.filtriU)
  assert (s.resistono<=s.filter(like='filtriE_').min(axis=1)).all()
  print(m,int(counts.percorsi.sum()),nt+len(orders),'eseguiti',flush=True)
 a=pd.read_csv(P/'audit_temi.csv')
 with open(P/'azioni_temi.zst','rb') as f:
  for n,b in zip(a.n,blocks(f),strict=True):assert len(zstd.ZstdDecompressor().decompress(b))==n*dtype.itemsize
 nv=np.load(P/'temi_TR.npz');x=nv['y'];assert tuple(nv['ids'].sum(1))==(7,3,4,10,14)
 y=pd.read_csv(OUT/'temi_TR.csv');cx=pd.read_csv(OUT/'coppie_TR.csv')
 assert cx[cx.gruppo=='panieri'].conti.sum()==90
 for r in y.itertuples():
  sl=slice(90) if r.gruppo=='panieri' else slice(90,None)
  j=list(z['labels']).index(r.strategia);k=list(z['labels']).index(r.riferimento)
  d=x[sl,:,list(z['scenari']).index(r.scenario),0,list(nv['temi']).index(r.esclusi)]
  assert abs(med(d[:,j])-med(d[:,k])-r.delta)<1.e-11
 assert nc+len(a)==83639 and total+a.n.sum()==39473312
 print('Totale',int(nc+len(a)),int(total+a.n.sum()),'OK')
if __name__=='__main__':verify()
