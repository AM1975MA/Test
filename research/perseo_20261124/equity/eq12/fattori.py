from pathlib import Path
import numpy as np,pandas as pd,sys,os
from scipy.optimize import minimize
F=Path('inputs/Perseo_F29/frozen');T=Path('tmp12');O=Path('eq12')
sys.path[:0]=[str(F/'project/u92'),str(F/'project/u46')]
from bars import metadata
from universe import cluster_sample
from types import SimpleNamespace as NS
M=['USA','EU','TR']
def src(p,a,b=None):
 s=Path(p).read_text();return s[s.index(a):s.index(b) if b else None]
def arrays(m):
 return dict(np.load(F/'corrette'/f'{m}.npz'))
def estrai(m,limit='2026-11-02'):
 # Il calendario di valutazione è l'unione delle date richieste. Nessuna posizione storica entra nella stima LIST.
 panels=arrays(m);dates=pd.DatetimeIndex(panels['dates'])
 dates=dates[(dates>='2020-01-02')&(dates<=limit)]
 d=dates[~dates.to_period('M').duplicated()]
 fixed=dates[dates.get_indexer(d[d<dates[-1]])+1] if m!='EU' else d
 other=pd.read_csv(F/'m5'/f'plan_{m}.csv',parse_dates=['date']).date
 idx=fixed.union(pd.DatetimeIndex(other)).intersection(dates).sort_values()
 code=src('m5/build.py','START=pd.Timestamp',"if __name__")
 code=code[:code.index('plan=pd.read_csv')]+"plan=pd.DataFrame(dict(known=dates0[dates0.get_indexer(idx)-1],a=None,b=None),index=idx)"+code[code.index(';plan_dates=plan.index'):]
 env=dict(globals(),ROOT=F,idx=idx,dates0=pd.DatetimeIndex(panels['dates']))
 exec('from scipy.stats import rankdata\nimport time,warnings\n'+code.replace('m2_work/corrette','corrette'),env)
 return env['extract'](m,pd.Timestamp(limit))
def prepara():
 import multiprocessing as mp
 with mp.get_context('fork').Pool(3) as pool:out=pool.map(estrai,M)
 import pickle
 with open(T/'input45','wb') as h:pickle.dump(out,h,protocol=5)
def stima(limit='2026-11-02',obj=None):
 if obj is None:
  import pickle
  obj=pickle.load(open(T/'input45','rb'))
 df,ev,cal=[pd.concat([o[i] for o in obj],ignore_index=True) for i in [0,1,3]]
 cal=cal[cal.h==21].groupby('origin_month').last_possible_maturity.agg(lambda x:x.max() if x.count()==3 else pd.NaT).dropna()
 tr=[v for o in obj for v in o[5] if v[2]<=pd.Timestamp(limit)]
 ev=ev[ev.date<=limit].copy()
 df=df[df.maturity<=limit]
 for x in [df,df[df.weekly],df[df.monthly]]:
  c=x.groupby('origin_month').market.nunique()
  cal=cal[cal.index.isin(c[c==3].index)]
 C=['beta','alpha_ctrl','volratio','risk_neutral','W21']
 ev[['D_LIST','ridge_raw','top_raw']]=np.nan
 log=[];L=1/12
 for mon,g in ev.groupby(ev.date.dt.to_period('M')):
  v=cal[cal<mon.start_time]
  if len(v)<6:continue
  ms=pd.period_range(end=v.index[-1],periods=6,freq='M')
  if not set(ms.astype(str))<=set(v.index):continue
  rows=[r for r in tr if r[1].to_period('M') in ms]
  assert max(r[2] for r in rows)<mon.start_time
  mm=pd.DataFrame([(m,d.to_period('M')) for m,d,*_ in rows],columns=['m','t'])
  w=(1/mm.groupby(['m','t']).m.transform('size')/18).to_numpy()
  assert abs(w.sum()-1)<1e-10
  n=np.array([len(r[5]) for r in rows]);idx=np.r_[0,n.cumsum()[:-1]]
  X=np.vstack([r[4]-r[4].mean(0) for r in rows])
  def win(y):
   u=np.sort(y)[-2];z=(y>u)*1.;f=y==u;z[f]=(2-z.sum())/f.sum();return z
  Y=np.concatenate([win(r[5]) for r in rows])
  def fun(b):
   z=X@b;mx=np.maximum.reduceat(z,idx);a=np.exp(z-np.repeat(mx,n))
   s=np.add.reduceat(a,idx);z0=(s*s-np.add.reduceat(a*a,idx))/2
   p=a*(np.repeat(s,n)-a)/np.repeat(z0,n)
   return .5*L*(b@b)+w@(np.log(z0)+2*mx-np.add.reduceat(z*Y,idx)),L*b+((p-Y)*np.repeat(w,n))@X
  opt=minimize(fun,np.zeros(5),jac=True,method='L-BFGS-B',options=dict(maxiter=60,ftol=1e-10,gtol=1e-6,maxls=40));assert opt.success
  t=df[df.origin_month.isin(ms.astype(str))].copy()
  S=['s'+str(j) for j in range(25)];R=['r'+str(j) for j in range(5)];Q=['q'+str(j) for j in range(5)]
  t['fac']=t.n/(t.n-1)
  def avg(t):return t.groupby(['market','origin_month']).mean(numeric_only=True).mean()
  raw=avg(t);t[S+R]=t[S+R].mul(t.fac,axis=0);p=avg(t)
  rb=np.linalg.solve(p[S].values.reshape(5,5)+L*p.fac*np.eye(5),p[R].values)
  tb=np.linalg.solve(raw[S].values.reshape(5,5)+L*np.eye(5),p[Q].values)
  x=g[C].values-g.groupby(['market','date'])[C].transform('mean').values
  ev.loc[g.index,['D_LIST','ridge_raw','top_raw']]=np.c_[x@opt.x,x@rb,.1+x@tb]
  log.append([str(mon),ms[0],ms[-1],v.max(),len(rows),sum(n),opt.nit,*opt.x,*rb,*tb])
 ev['active']=ev.D_LIST.notna()
 return ev,pd.DataFrame(log,columns='mese primo ultimo maturazione origini righe iterazioni'.split()+[s+str(i) for s in ['LIST','R','TOP'] for i in range(5)])
if __name__=='__main__':
 if not (T/'input45').exists():prepara()
 e,l=stima();e.to_pickle(T/'fattori');l.to_csv(O/'m45.csv',index=False)
 print(l.iloc[[0,-1],:7])
