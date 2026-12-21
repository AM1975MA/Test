"""Ricostruzione alternativa dalla contabilità degli ordini per i controlli ET184 e le ricomposizioni mirate."""
from motore import *
import comune as cm
from stress import rebuild
T=cm.s
L=json.loads((O/'scelte.json').read_text())
items=list(dict.fromkeys(['UNICA','F7','E14','E0414','E0414+C','A00','B10','D00','S00','S10','S11',L['TUTTI_58'],L['ESTERI_58'],L['TR_58']]))
REC={k:Recipe(**T['models'][k]) for k in items}
REC['R0']=Recipe(**T['models']['E0000_01000'])
REC['R1']=Recipe(**T['models']['E0000_01100'])
REC['R2']=replace(REC['R1'],rule='EDUE')
REC['R3']=replace(REC['R0'],rule='EPARI')
REC['R4']=replace(REC['R1'],pol='STRONG')
REC['R2senzaC']=replace(REC['R2'],pol='REF')
assert REC['R1']==replace(REC['S11'],rule='E0000') and REC['R0']==replace(REC['S10'],rule='E0000')
MAP={k:k for k in items};MAP.update({'R0':'E0000_01000','R1':'E0000_01100'})
listed=list(REC)
dt=np.dtype([('r','u2'),('mod','u1'),('day','u2'),('id','u2'),('qty','f8'),('price','f8'),('fee','f8'),('stop','u1')])
def audit(t,x,rec,p):
 z=t.z;m=z.m;nav=x['nav'];fills=x['fills'];r=t.r
 f=np.array([(r,listed.index(rec),u.day,ids[m][u.ticker],u.quantity,u.price,u.cost,int(u.kind=='STOP')) for u in fills],dtype=dt)
 i=f['day'].astype(int);j=f['id'].astype(int);sh=f['qty'];notional=sh*f['price'];fee=f['fee']
 assert np.all(z.q['observed'][i,j]) and (r==0 or mask[m][r-1,j].all())
 assert np.max(abs(fee-1-abs(notional)*.0015))<1e-8
 cash=10000-np.bincount(i,notional+fee,minlength=z.n).cumsum()
 un,rev=np.unique(j,return_inverse=True)
 ht=np.zeros((z.n,len(un)));np.add.at(ht,(i,rev),sh);np.cumsum(ht,axis=0,out=ht)
 chk=cash[:-1]+(ht[:-1]*z.q['O'][1:,un]).sum(axis=1)
 err=np.max(abs(nav[1:]-chk))
 assert err<1e-6 and np.min(ht)>-1e-6 and cash.min()>-1e-6
 assert (i>=z.start).sum()==x['orders'][z.start:].sum()
 return f,[m,r,rec,len(f),(i>=z.start).sum(),err,cash.min(),ht.min()]
def work(job):
 m,rs,raw=job;z=market(m);order=[];auditrows=[];allval=[];daily=[];event=[]
 for r in rs:
  paths={t:path(m,r,t) for t in types}
  pred={typ:(runpred if not r and typ=='D' else predcache(typ,r)) for typ in need}
  one=[]
  for key,rec in REC.items():
   t=paths[rec.typ];p=pred.get(rec.typ)
   for sc in SC[:1] if raw else SC:
    x=apply(t,p,rec,sc,details=not raw and sc=='base')
    if not raw and sc=='base':
     f,log=audit(t,x,key,p);order.append(f);auditrows.append(log)
     if r in VALID or not r:daily.append(x['nav'][z.start:])
    one.append(np.r_[metr(t,x),np.diff(np.log(x['nav'][z.months]))])
  allval.append(np.asarray(one).reshape(len(REC),1 if raw else 4,-1))
  if not raw:
   t=paths['NO_CLUSTER'];p=pred['NO_CLUSTER'];ff=signal(t,p,'C')
   for k in np.flatnonzero(z.test):
    a,b=t.ids[k]
    event.append([r,z.ix[k],a,b,ff[k],t.info[k,2],t.raw[k,6]])
 if not raw:
  np.savez_compressed(W4/f'ord_{m}_{rs[0]:03}.npz',fills=np.concatenate(order),events=np.array(event,dtype=np.int32),nav=np.array(daily),rs=np.array([i for i in rs if i==0 or i in VALID]))
 return m,rs,np.stack(allval),auditrows
def main(raw=False):
 global mask,ids,types,need,runpred
 assert cm.seal()
 setup();loadpred('train','valid')
 mask={m:np.load(W/f'mask_{m}.npy') for m in M}
 ids={m:{v:i for i,v in enumerate(market(m).q['tickers'])} for m in M}
 types=sorted(set(rec.typ for rec in REC.values()))
 for m in M:
  for t in types:choices(m,t)
 need=sorted(set(rec.typ for rec in REC.values() if rec.pol!='REF'))
 runpred=train(('D',0))
 if raw:rebuild()
 else:
  (O/'ricomposte.json').write_text(json.dumps({k:asdict(v) for k,v in REC.items()},indent=1)+'\n')
  for m in M:
   z=market(m)
   np.savez_compressed(W4/f'indice_{m}.npz',date=z.days.strftime('%Y-%m-%d').to_numpy(dtype='U10'),tickers=np.array(list(ids[m])),start=z.start)
 j=[(m,list(range(i,min(i+25,301))),raw) for m in M for i in range(0,301,25)]
 d=np.zeros((len(REC),301,3,1 if raw else 4,67));allrows=[]
 with mp.get_context('fork').Pool(7) as ex:
  for i,(m,rs,v,logs) in enumerate(ex.imap(work,j)):
   d[:,rs,M.index(m)]=v.transpose(1,0,2,3);allrows.extend(logs)
   if (i+1)%10==0:print('ricomposte',raw,i+1,flush=True)
 assert np.isfinite(d).all() and (d[:,:,:,:,7]>0).all()
 if not raw:
  aud=pd.DataFrame(allrows,columns='area r modello ordiniTot periodo err cassaMin quotaMin'.split())
  cm.save(aud,'riscontro_ordini.csv.gz')
  cm.save(aud.groupby(['area','modello']).agg(conti=('r','size'),ordiniTot=('ordiniTot','sum'),periodo=('periodo','sum'),errMax=('err','max'),cassaMin=('cassaMin','min'),quotaMin=('quotaMin','min')).reset_index(),'contabilita.csv')
  a,r,m=cm.openall()
  for k,key in MAP.items():
   expected=a[cm.idc(key)]
   np.testing.assert_array_equal(expected,d[listed.index(k)][r,[M.index(h) for h in m]])
  print('conti verificati',len(aud),'errore massimo',aud.err.max(),flush=True)
 np.save(W4/('senza.npy' if raw else 'nuove.npy'),d)
if __name__=='__main__':main('raw' in sys.argv)
