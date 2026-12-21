"""Riporta la famiglia completa ET188 per i contrasti pertinenti. Aggiunge un solo intervallo descrittivo."""
from misure import *
def run():
 z=np.load(P/'percorsi_TR.npz');x=z['orig'][:90,:,0,41:75]
 duration=np.diff(z['dates'][z['months'][24:]].astype('datetime64[D]')).astype(int).sum()
 source=pd.read_csv(H.parent/'et188/out/bande.csv.gz').query("area=='TR'")
 rows=[]
 labs=['UNICA:base','F7:base','E14:base','E0013:base','DIN:base','UNICA:O_7']
 for h in (6,3,12):
  rnd=np.random.default_rng(20261221+h)
  k=((rnd.integers(0,34,(4000,(34+h-1)//h,1))+np.arange(h))%34).reshape(4000,-1)[:,:34]
  freq=np.array([np.bincount(y,minlength=34) for y in k])
  mat=np.vstack([np.ones(34),freq])@(x.reshape(-1,34).T*365.2425/duration)
  y=np.median(np.expm1(mat.reshape(-1,90,6)),axis=1)
  for b,c in [(1,0),(2,0),(3,0),(4,0),(5,0),(3,2)]:
   key=labs[b]+'/'+labs[c];old=source[(source.blocco==h)&(source.contrasto==key)]
   d=y[:,b]-y[:,c];q=np.quantile(d[1:],[.025,.975])
   lo=hi=np.nan
   if c==0:
    assert len(old)==1 and old.famiglia.item()==1316
    np.testing.assert_allclose(np.r_[d[0],q],old[['delta','q025','q975']].values[0],atol=2.e-12,rtol=0)
    lo,hi=old.lo95.item(),old.hi95.item();assert lo<=0<=hi
   else:assert not len(old)
   rows.append([h,key,d[0],*q,lo,hi,1316 if not c else None])
 save(pd.DataFrame(rows,columns='blocco confronto delta q025 q975 loSim hiSim confronti'.split()),OUT/'incertezza_TR.csv')
if __name__=='__main__':run()
