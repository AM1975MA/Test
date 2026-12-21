from pathlib import Path
import os,sys,json,hashlib,time
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd
U=Path(__file__).resolve().parent;root=U.parent;W=root/'tmp183';O=U/'out'
M=['USA','EU','TR'];SC=['base','cost','lag','joint']
defs=json.loads((O/'regole.json').read_text());RULES=list(defs)
core=RULES[5:];assert len(core)==16
g=pd.read_csv(U/'griglia_cambio.csv',parse_dates=['date','fx_date'])
DATES=pd.DatetimeIndex(g.date)
I=np.flatnonzero(~DATES.to_period('M').duplicated()).astype('i');N=len(I)-1
CUT=np.array([22,34,46,58],dtype='i');START=[24,36,48];END=[36,48,58]
assert N==58 and [str(d.date()) for d in DATES[I[CUT]]]==['2023-11-01','2024-11-01','2025-11-03','2026-11-02']
FX=g.usd_per_eur.to_numpy()
def yrs(i,j):return (DATES[I[j]]-DATES[I[i]]).days/365.2425
Y=yrs(0,N)
R=np.arange(300);TR=R[R%100<70];VA=R[R%100>=70]
IDX={'scelta':TR,'verifica':VA,'tutti':R}
WS=np.array([(a,b,100-a-b) for a in range(101) for b in range(101-a)]+[(100/3,)*3])/100
THIRDS=len(WS)-1;HALF=np.where((WS==[.5,0,.5]).all(1))[0].item()
assert len(WS)==5152 and np.allclose(WS.sum(1),1)
BUDGET=[0,20,22,23,24,25,26,27,28,30,35,40,100]
def save(d,f):
 d.to_csv(O/f,index=False,float_format='%.13g',compression={'method':'gzip','mtime':0} if str(f).endswith('.gz') else None)
def wt(k):return (100*WS[k]).tolist()
def load(n,rows=R,sc='base',fx=True,raw=False):
 pre='senza' if raw else 'nav'
 a=np.load(W/f'{pre}_{n}.npy',mmap_mode='r')
 p=np.ascontiguousarray(a[SC.index(sc),rows,:,:])
 if fx:p[:,0,:]/=FX
 return p
def schedule(w,a=0,b=N):
 if np.ndim(w)==0:return np.tile(WS[int(w)],(b-a,1))
 if np.shape(w)==(3,) and np.issubdtype(np.array(w).dtype,np.integer):
  assert (a,b)==(24,58)
  return WS[np.repeat(w,[12,12,10])]
 if np.shape(w)==(3,):return np.tile(w,(b-a,1))
 assert np.shape(w)==(b-a,3)
 return w
def path(p,w,a=0,b=N,fee=.003,full=False):
 # Ricostruzione Python indipendente. Ogni mese parte con il patrimonio dopo il trasferimento.
 z=schedule(w,a,b)
 assert np.allclose(z.sum(1),1) and z.min()>=0
 q=p[:,:,I[a:b+1]];legs=q[:,:,1:]/q[:,:,:-1];end=legs*z.T[None,:,:]
 gross=end.sum(1)
 turn=np.zeros_like(gross)
 turn[:,:-1]=np.abs(end[:,:,:-1]/gross[:,None,:-1]-z[1:].T).sum(1)
 net=gross*(1-fee*turn)
 nav=np.ones((len(p),I[b]-I[a]+1));month=np.column_stack([np.ones(len(p)),net.cumprod(1)])
 for j,k in enumerate(range(a,b)):
  i,l=I[k:k+2]
  h=p[:,:,i+1:l+1]/p[:,:,i,None]
  nav[:,i-I[a]+1:l-I[a]+1]=month[:,j,None]*(h*z[j][None,:,None]).sum(1)
 high=np.maximum.accumulate(nav,axis=1)
 post=nav.copy();post[:,I[a:b+1]-I[a]]=month
 dd=1-(post/high).min(1)
 np.testing.assert_allclose(nav[:,-1],month[:,-1],rtol=1.e-11,atol=1.e-12)
 cagr=month[:,-1]**(1/yrs(a,b))-1
 if full:return cagr,dd,np.log(net),turn,nav,post
 return cagr,dd
def stats(c,d):
 return dict(n=len(c),med=np.median(c),p10=np.quantile(c,.1),p90=np.quantile(c,.9),avg=c.mean(),dd50=np.median(d),dd90=np.quantile(d,.9),ddMax=d.max(),aboveDD=(d>.25+1e-12).mean(),both=((c>.30)&(d<=.25+1e-12)).mean())
def metric(G,n,cut):
 x=G[:,:,cut,0]**(1/yrs(0,CUT[cut]))-1;d=G[:,:,cut,1]
 med,p10=np.percentile(x,[50,10],axis=0);dd=np.quantile(d,.9,axis=0)
 return pd.DataFrame(dict(rule=n,k=np.arange(len(WS)),USA=WS[:,0]*100,EU=WS[:,1]*100,TR=WS[:,2]*100,med=med,p10=p10,dd90=dd,both=((x>.3)&(d<=.25+1e-12)).mean(0)))
def best(tab,budget):
 valid=tab[tab.dd90<=budget/100+1e-12] if budget else tab.iloc[:0]
 fall=valid.empty
 z=tab if fall else valid
 keys=['med','p10','dd90','rule','USA','EU'] if not fall else ['dd90','med','p10','rule','USA','EU']
 row=z.sort_values(keys,ascending=[k not in ['med','p10'] for k in keys]).iloc[0].to_dict()
 return {**row,'budget':budget,'fallback':int(fall and budget!=0),'n_feasible':len(valid)}
def lookup(plans,n,budget,cut):
 s=plans[(plans.group==n)&(plans.budget==budget)&(plans.cut==cut)].iloc[0];return s.rule,int(s.k)
def wf(plans,n,budget):return [lookup(plans,n,budget,i)[1] for i in range(3)]
