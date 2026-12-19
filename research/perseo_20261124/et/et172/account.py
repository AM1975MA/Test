import sys,os,multiprocessing as mp
sys.path[:0]=['q172/prova','et166']
import esposizione as e
import pandas as pd,numpy as np
from pathlib import Path
from data import prices
D=Path('et172')
def run(job):
 key,sc,seed=job;t=tape.copy()
 if key:
  rng=np.random.default_rng(max(0,seed))
  for l,h,idx,neg in plans[key]:
   w=t[l:h,idx];loss=w*neg*.5
   budget=loss.sum(1)
   if seed>=0:
    order=rng.permutation(len(idx));cap=w[:,order]*.5
    loss[:,order]=np.minimum(cap,np.maximum(0,budget[:,None]-(np.cumsum(cap,axis=1)-cap)))
   assert np.allclose(loss.sum(1),budget)
   t[l:h,idx]-=loss;t[l:h,-2]+=budget
 assert np.allclose(t.sum(1),tape.sum(1)) and t.min()>=-1e-10
 result=e.c.run_native(pk,t,sc)
 nav=result['nav']
 if key==0:assert np.max(abs(nav.to_numpy()-ref[sc]))<1e-6
 v=nav.loc['2024':];s=e.c.summary(v)
 if seed<0:
  v.to_csv(D/f'nav_{m}_{key}_{sc}.csv',header=['nav'])
  result['fills'].to_csv(D/f'trades_{m}_{key}_{sc}.csv',index=False)
 return [m,key,sc,seed,s['cagr'],s['maxdd'],s['final'],result['engine_error']]
def setup(m):
 global pk,tape,ref,plans
 if m=='EU':
  # Recover the frozen EU reserve decision from dated UNICA target weights, never from returns.
  import types
  hist=pd.read_csv('q172/prova/out/e_nav.csv.gz',parse_dates=['date']).query("market=='EU' and arm=='UNICA' and scenario=='base'").set_index('date')
  def reviewed(p,*args):
   h=hist.loc[p.index]
   return pd.DataFrame(dict(updated_veto=False),index=p.index)
  sys.modules['extra']=types.SimpleNamespace(reviewed=reviewed)
 pk,tape=e.environment(m)[0]['UNICA'];dates,names,*_=prices(m)
 if m=='EU':
  for col,key in [('A','d1'),('B','d2')]:
   ids=pk.q[key][0];assert np.array_equal(pk.q['tickers'][ids],hist[col.lower()])
   idx=np.arange(len(tape));old=tape[idx,ids].copy();target=hist[col].values
   assert np.isnan(target[-1]) and np.isfinite(target[:-1]).all();target=target.copy();target[-1]=old[-1]
   assert np.all(np.isclose(old,target)|np.isclose(old,2*target))
   tape[idx,ids]=target;tape[:,-2]+=old-target
  assert np.allclose(tape.sum(1),1)
 refs=pd.read_csv('q172/prova/out/e_nav.csv.gz',float_precision='round_trip').query("market==@m and arm=='UNICA'")
 ref={sc:d.nav.to_numpy() for sc,d in refs.groupby('scenario')}
 plans={};rows=[]
 for k in (5,10,20):
  a=np.load(D/f'{m}{k}.npy',mmap_mode='r')
  edges=np.r_[0,np.flatnonzero(np.diff(a[:,0]))+1]
  assert len(edges)==34
  loc=pk.days.get_indexer(dates[a[edges,1].astype(int)])
  assert (loc>=0).all() and pk.days[loc].isin(pk.plans.index).all()
  plans[k]=[]
  for start,l,h in zip(edges,loc,np.r_[loc[1:],len(tape)]):
   h=min(h,pk.days.searchsorted(pk.plans.index[pk.plans.index>pk.days[l]][0]) if (pk.plans.index>pk.days[l]).any() else h)
   n=int(np.sum(a[start:,1]==a[start,1]))
   z=a[start:start+n];ts=names[z[:,2].astype(int)]
   idx=np.flatnonzero((tape[l:h,:-2]>1e-10).any(0));symbols=pk.q['tickers'][idx]
   pos=ts.get_indexer(symbols)
   assert (pos>=0).all(),(m,k,l,symbols,pos)
   pred=z[pos,9:12].sum(1);neg=pred<0
   plans[k].append((l,h,idx,neg))
   for name,f,w in zip(symbols,pred,tape[l,idx]):rows.append([m,k,pk.days[l],name,f,w])
 pd.DataFrame(rows,columns='m k date ticker pred weight'.split()).to_csv(D/f'decisions_{m}.csv',index=False)
if __name__=='__main__':
 for m in (sys.argv[2:] or ['USA','EU','TR']):
  setup(m)
  jobs=[(k,sc,-1) for k in [0,5,10,20] for sc in ('base','cost')]
  with mp.get_context('fork').Pool(7) as pool:
   rows=pool.map(run,jobs)
   print(rows,flush=True)
   rows+=pool.map(run,[(k,'base',seed) for k in (5,10,20) for seed in range(128)])
  pd.DataFrame(rows,columns='m k sc seed cagr maxdd final err'.split()).to_csv(D/f'account_{m}.csv',index=False)
