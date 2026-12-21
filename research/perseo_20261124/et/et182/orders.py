"""Ordini dei confronti e riconciliazione diretta di ogni NAV su aperture."""
from finish import *
import gzip
def batch(group):
 m,lo=group;z=market(m);q=z.q
 names={v:i for i,v in enumerate(q['tickers'])}
 mask=np.load(W/f'mask_{m}.npy')
 audit=[];store=[];plans=[];pathvals=[]
 for r in range(lo,lo+25):
  for key,rec in RECS.items():
   t=path(m,r,rec.typ)
   pred=predcache(rec.typ,r) if rec.pol!='REF' else None
   x=apply(t,pred,rec,details=True)
   nav=x['nav'];fills=x['fills']
   ids,weights=apply(t,pred,rec,output=True)
   assert mask[r-1,t.ids[z.test]].all()
   i=np.array([f.day for f in fills]);j=np.array([names[f.ticker] for f in fills])
   shares=np.array([f.quantity for f in fills]);fee=np.array([f.cost for f in fills])
   value=shares*np.array([f.price for f in fills])
   assert mask[r-1,j].all() and q['observed'][i,j].all()
   assert np.max(abs(fee-1-abs(value)*.0015))<1e-8
   cash=10000-np.bincount(i,value+fee,minlength=z.n).cumsum()
   un,reverse=np.unique(j,return_inverse=True)
   hold=np.zeros((z.n,len(un)));np.add.at(hold,(i,reverse),shares)
   np.cumsum(hold,axis=0,out=hold)
   check=cash[:-1]+(hold[:-1]*q['O'][1:,un]).sum(axis=1)
   err=np.max(abs(nav[1:]-check))
   assert err<1.e-6 and np.min(hold)>-1.e-6 and cash.min()>-1.e-6,(r,key,err,hold.min(),cash.min())
   assert (i>=z.start).sum()==x['orders'][z.start:].sum()
   assert abs(RES.at[(m,r,key),'cagr']-metr(t,x)[0])<1e-10
   audit.append([m,r,key,len(i),sum(i>=z.start),err,cash.min(),hold.min()])
   days=z.days.strftime('%Y-%m-%d').to_numpy() if False else DATES[m]
   store.extend([(m,r,key,days[f.day],f.ticker,f.kind,f.price,f.quantity,f.cost) for f in fills])
   if key in ['POST','MAIN','EXTRA','MAX900','E0414+C','UNICA']:
    for e in np.flatnonzero(z.test):
     k=z.ix[e];a,b=ids[k]
     plans.append([m,r,key,days[k],q['tickers'][a],q['tickers'][b],*weights[k],*t.info[e]])
    pathvals.append(nav[z.start:])
 frame=pd.DataFrame(store,columns='market r strategy day ticker kind price qty fee'.split())
 n=OUT/('ordini_post' if EXTRA else 'ordini');n.mkdir(exist_ok=True)
 frame.to_csv(n/f'{m}_{lo:03}.csv.gz',index=False,compression={'method':'gzip','mtime':0,'compresslevel':2},float_format='%.16g')
 if not EXTRA:np.save(W/f'nav_{m}_{lo:03}.npy',np.stack(pathvals))
 return audit,plans
def main():
 global RECS,RES,DATES,EXTRA
 EXTRA='post' in sys.argv
 setup();loadpred('train','valid')
 rec=json.loads((OUT/'ricette.json').read_text())
 RECS={k:Recipe(**rec[k]) for k in [*STRAT,'MAIN','EXTRA','MAX900']}
 if EXTRA:RECS={'POST':Recipe(**json.loads((OUT/'post.json').read_text())['spec'])}
 RES=pd.read_csv(OUT/('post_conti.csv.gz' if EXTRA else 'conti.csv.gz')).query("scenario=='base'").set_index(['market','r','name'])
 DATES={m:market(m).days.strftime('%Y-%m-%d').to_numpy() for m in M}
 result=pool(batch,[(m,i) for m in M for i in range(1,301,25)],6)
 log=pd.DataFrame(list(chain.from_iterable(x[0] for x in result)),columns='market r name total period error cash_min qty_min'.split())
 write(log,'audit_post.csv.gz' if EXTRA else 'audit_ordini.csv.gz')
 plans=pd.DataFrame(list(chain.from_iterable(x[1] for x in result)),columns='market r name date a b target_a target_b w7 orig state reserve'.split())
 write(plans,'piani_post.csv.gz' if EXTRA else 'piani_apertura.csv.gz')
 print(log[['period','total']].sum(),log.error.max(),flush=True)
 if EXTRA:return
 for m in M:
  a=np.concatenate([np.load(x) for x in sorted(W.glob(f'nav_{m}_*.npy'))]);z=market(m)
  assert len(a)==1500
  np.savez_compressed(OUT/f'nav_{m}.npz',days=z.days[z.start:].values,strategies=['UNICA','E0414+C','MAIN','EXTRA','MAX900'],nav=a.reshape(300,5,-1))
if __name__=='__main__':main()
