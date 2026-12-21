"""Ricostruzione delle quote in condizioni di stress sui 270 e sui tre cataloghi interi."""
from controllo import *
codes=['UNICA','E14','S00','S11','R2','R3']
def onecheck(r):
 out=[]
 for j,m in enumerate(M):
  z=market(m);q=z.q
  ts={t:path(m,r,t) for t in types}
  pred=predcache('NO_CLUSTER',r)
  for n in codes:
   rec=REC[n];t=ts[rec.typ]
   for si,sc in enumerate(SC):
    if si==0:continue
    x=apply(t,pred if rec.pol!='REF' else None,rec,sc,details=True)
    ref=expected[listed.index(n),r,j,si]
    np.testing.assert_array_equal(metr(t,x),ref[:9])
    fills=x['fills'];ix=np.array([v.day for v in fills]);jt=np.array([names[m][v.ticker] for v in fills])
    qty=np.array([v.quantity for v in fills]);px=np.array([v.price for v in fills]);fees=np.array([v.cost for v in fills]);stop=np.array([v.kind=='STOP' for v in fills])
    lag=si//2;cost=.003 if si%2 else .0015
    assert q['observed'][ix,jt].all()
    calc=q['O'][ix,jt].copy()
    i=ix[stop];a=jt[stop]
    dist=q['dist'][i-lag,a].astype(float) if rec.brake else .055
    barrier=q['PC'][i,a]*(1-dist)
    calc[stop]=np.minimum(calc[stop],barrier)*(.999 if si==3 else 1.)
    perr=np.max(np.abs(px-calc)/px)
    assert perr<1e-10,(perr,r,m,n,sc)
    vol=px*qty
    fe=np.max(abs(fees-1-cost*abs(vol)))
    cash=10000-np.bincount(ix,vol+fees,minlength=z.n).cumsum()
    un,rev=np.unique(jt,return_inverse=True)
    positions=np.zeros((z.n,len(un)));np.add.at(positions,(ix,rev),qty)
    np.cumsum(positions,axis=0,out=positions)
    nav=cash[:-1]+(positions[:-1]*q['O'][1:,un]).sum(1)
    err=abs(nav-x['nav'][1:]).max()
    assert err<1e-6 and fe<1e-8 and positions.min()>-1e-6 and cash.min()>-1e-6
    out.append([m,r,n,sc,len(fills),np.sum(ix>=z.start),err,perr,fe])
 return out
if __name__=='__main__':
 setup()
 types={REC[k].typ for k in codes}
 expected=np.load(W4/'nuove.npy',mmap_mode='r')
 names={m:{v:i for i,v in enumerate(market(m).q['tickers'])} for m in M}
 result=pool(onecheck,VALID+[0],6)
 d=pd.DataFrame([row for rows in result for row in rows],columns='area r modello scenario ordini periodo errNAV errPrezzoRel errCosti'.split())
 out=d.groupby(['area','modello','scenario']).agg(conti=('r','size'),ordini=('ordini','sum'),periodo=('periodo','sum'),errNAV=('errNAV','max'),errPrezzoRel=('errPrezzoRel','max'),errCosti=('errCosti','max')).reset_index()
 cm.save(out,'contabilita_stress.csv')
 print(len(d),d.errNAV.max(),d.errPrezzoRel.max(),d.errCosti.max())
