"""ET185. Stima diretta del valore di un solo cambio e simulazione dei conti."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'et182'))
from layers import *
from metodi import *
REC={k:Recipe(**v) for k,v in json.loads((ROOT/'et184/out/ricomposte.json').read_text()).items() if k in STOR}
assert set(REC)==set(STOR)
def init(which):
 global preds,ids,masks
 setup()
 for m in M:choices(m,'NO_CLUSTER')
 types=json.loads((ROOT/'et184/out/schema.json').read_text())['pred']
 a=np.load(ROOT/f'et184/dati/segnali_{which}.npz')
 rs=TRAIN if which=='train' else VALID+[0]
 assert list(a['r'])==rs
 preds={r:dict(zip(types,v)) for r,v in zip(rs,a['y'])}
 ids={m:{v:i for i,v in enumerate(market(m).q['tickers'])} for m in M}
 masks={m:np.load(W/f'mask_{m}.npy') for m in M} if (W/'mask_TR.npy').exists() else None
 return rs
def custom(t,w,sc='base',details=False):
 u=NS(**vars(t));u.info=t.info.copy();u.info[t.z.test,1]=w
 return run(u,'E0000',sc,cap=False,shock=False,details=details)
def evento(r):
 p=preds[r]['NO_CLUSTER'];rows=[]
 for j,m in enumerate(M):
  t=path(m,r,'NO_CLUSTER');z=t.z;ix=np.flatnonzero(z.test)
  x=p[p[:,11]==j]; np.testing.assert_allclose(x[:,:12],learn(t),rtol=0,atol=1e-12,equal_nan=True)
  ref=custom(t,.5)['nav'];np.testing.assert_array_equal(ref,apply(t,None,REC['R3'])['nav'])
  d=np.full((len(ix),10),np.nan);weights=np.full(len(ix),.5)
  for a,k in enumerate(ix):
   end=z.end[k]+1;start=z.ix[k]
   d[a,:6]=[*t.ids[k],z.days[start].toordinal(),z.days[z.cut[k]].toordinal(),z.days[end].toordinal() if end<z.n else 999999,t.info[k,0]]
   if end>=z.n:continue
   for b,v in enumerate([2/3,1/3,.75,.25]):
    weights[a]=v;nav=custom(t,weights)['nav'];weights[a]=.5
    assert np.array_equal(nav[:start+1],ref[:start+1])
    d[a,6+b]=np.log(nav[end]/ref[end])
  rows.append(np.c_[x,d])
 return np.concatenate(rows)
def preparation(which,rs):
 x=np.stack(pool(evento,rs));np.savez_compressed(TMP/f'coppie_{which}.npz',r=rs,x=x)
 print('Coppie',which,x.shape,flush=True)
 if which=='valid':x=np.concatenate((np.load(TMP/'coppie_train.npz')['x'],x))
 pred,logs=forecast(x,len(TRAIN))
 if which=='valid':
  np.testing.assert_allclose(pred[:len(TRAIN)],np.load(TMP/'segnali_train.npz')['pred'],atol=1e-13,rtol=0,equal_nan=True)
 else:save(logs,'cronologia.csv')
 pred=pred[-len(rs):];w=policies(x[-len(rs):],pred)
 np.savez_compressed(TMP/f'segnali_{which}.npz',r=rs,pred=pred,w=w)
 print('Previsioni',which,pred.shape,flush=True)

dt=np.dtype([('r','u2'),('mod','u1'),('day','u2'),('id','u2'),('qty','f8'),('price','f8'),('fee','f8'),('stop','u1')])
def audit(t,x,rec,sc):
 z=t.z;m=z.m;q=z.q;nav=x['nav'];r=t.r;si=SC.index(sc)
 f=np.array([(r,NOMI.index(rec),u.day,ids[m][u.ticker],u.quantity,u.price,u.cost,int(u.kind=='STOP')) for u in x['fills']],dtype=dt)
 i=f['day'].astype(int);j=f['id'].astype(int);sh=f['qty'];px=f['price'];vol=sh*px;fee=f['fee']
 assert np.all(q['observed'][i,j]) and (r==0 or masks[m][r-1,j].all())
 fe=np.max(abs(fee-1-abs(vol)*(.003 if si%2 else .0015)))
 calc=q['O'][i,j].copy();st=f['stop']>0;ii=i[st];jj=j[st]
 dist=q['dist'][ii-si//2,jj].astype(float) if rec!='UNICA' else .055
 calc[st]=np.minimum(calc[st],q['PC'][ii,jj]*(1-dist))*(.999 if si==3 else 1.)
 pe=np.max(abs(px-calc)/px)
 cash=10000-np.bincount(i,vol+fee,minlength=z.n).cumsum()
 un,rev=np.unique(j,return_inverse=True)
 ht=np.zeros((z.n,len(un)));np.add.at(ht,(i,rev),sh);np.cumsum(ht,axis=0,out=ht)
 chk=cash[:-1]+(ht[:-1]*q['O'][1:,un]).sum(axis=1)
 err=np.max(abs(nav[1:]-chk))
 assert err<1e-6 and np.min(ht)>-1e-6 and cash.min()>-1e-6 and fe<1e-8 and pe<1e-10
 assert (i>=z.start).sum()==x['orders'][z.start:].sum()
 return f,[m,r,rec,sc,len(f),(i>=z.start).sum(),err,fe,pe,cash.min(),ht.min()]
def metrics(t,x,raw):
 z=t.z;n=x['nav'];m=z.months;start=m[24];v=n[start:];sl=slice(start,-1)
 y=(z.days[-1]-z.days[start]).days/365.2425
 def dd(b):return 1.-np.min(b/np.maximum.accumulate(b))
 if raw:return [(v[-1]/v[0])**(1/y)-1,dd(v),(n[-1]/n[z.start])**(1/z.y)-1]
 return [*metr(t,x),(v[-1]/v[0])**(1/y)-1,dd(v),x['orders'][sl].sum(),x['turnover'][sl].sum()/y,x['fees'][sl].sum(),x['stops'][sl].sum(),dd(n[start:m[34]+1]),dd(n[start:m[46]+1]),*np.diff(np.log(n[m]))]
def account(job):
 m,rs,raw,phase,k=job;z=market(m);mi=M.index(m)
 logs=[];orders=[];res=[]
 for r in rs:
  p=preds[r];loc=p['NO_CLUSTER'][:,11]==mi
  ts={t:path(m,r,t) for t in ['NO_CLUSTER','D']};t=ts['NO_CLUSTER']
  values=[];ww=weights[r][:,loc];flip=signal(t,p['NO_CLUSTER'],'C')
  flip[z.stamp<START]=0
  tb=NS(**vars(t));tb.info=t.info.copy();tb.info[z.test&(z.stamp<START),0]=.5
  for key in NOMI:
   for sc in (['base'] if raw else SC):
    details=not raw and (sc=='base' or (r in VALID+[0] and key in ['R3','R2','UNICA','DIN',*extra]))
    if key in REC:
     rec=REC[key];u=ts[rec.typ];x=apply(u,p[rec.typ],rec,sc,details=details)
    elif key=='R2dal24':x=run(tb,'EDUE',sc,flip=flip,cap=False,shock=False,details=details)
    else:x=custom(t,ww[DINAM.index(key)],sc,details=details)
    if details:
     f,log=audit(t,x,key,sc);logs.append(log)
     if sc=='base':orders.append(f)
    values.append(metrics(t,x,raw))
  res.append(np.array(values).reshape(len(NOMI),1 if raw else 4,-1))
 if orders:np.savez_compressed(TMP/f'ordini_{phase}_{m}_{k}.npz',fills=np.concatenate(orders))
 return mi,k,np.array(res),logs
def simulate(phase,rs,raw=False):
 global weights,extra
 w=np.load(TMP/f'segnali_{phase}.npz');assert list(w['r'])==rs
 weights=dict(zip(rs,w['w']));extra=[] if phase=='train' else list(json.loads((OUT5/'scelte.json').read_text())['finali'].values())
 if phase=='train' and not raw:
  dates=[]
  for m in M:
   z=market(m);dates.append(z.days[z.months].strftime('%Y-%m-%d').tolist())
   np.savez_compressed(TMP/f'indice_{m}.npz',date=z.days.strftime('%Y-%m-%d').to_numpy(dtype='U10'),tickers=np.array(list(ids[m])),start=z.start)
  dump(dates,'mesi.json')
 d=np.empty((len(rs),3,len(NOMI),1 if raw else 4,3 if raw else 75));au=[]
 jobs=[(m,rs[k:k+15],raw,phase,k) for m in M for k in range(0,len(rs),15)]
 with mp.get_context('fork').Pool(7) as ex:
  for i,(mi,k,val,log) in enumerate(ex.imap(account,jobs)):
   d[k:k+len(val),mi]=val;au.extend(log)
   if not (i+1)%10:print('conti',phase,raw,i+1,flush=True)
 assert np.isfinite(d).all()
 if not raw:
  out=pd.DataFrame(au,columns='area replica modello scenario ordini tot58 err fee px cassa quote'.split())
  save(out,f'controlli_{phase}.csv.gz')
  save(out.groupby(['area','modello','scenario']).agg(conti=('replica','size'),ordini=('ordini','sum'),tot58=('tot58','sum'),NAV=('err','max'),fee=('fee','max'),px=('px','max'),cassa=('cassa','min'),quote=('quote','min')).reset_index(),f'audit_{phase}.csv')
  np.testing.assert_array_equal(d[:,:,7:,0,17:41],np.broadcast_to(d[:,:,0:1,0,17:41],d[:,:,7:,0,17:41].shape))
 np.savez_compressed(TMP/f'{"raw" if raw else "conti"}_{phase}.npz',r=rs,y=d)
if __name__=='__main__':
 phase=sys.argv[1]
 if phase=='raw':
  from stress import rebuild
  rebuild()
  for f in ['train','valid']:simulate(f,init(f),True)
 else:
  assert phase in ['train','valid']
  if phase=='valid':assert (OUT5/'scelte.json').exists()
  rs=init(phase)
  if '--conti' not in sys.argv:preparation(phase,rs)
  simulate(phase,rs)
