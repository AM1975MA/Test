import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,pandas as pd
from pathlib import Path
from functools import lru_cache
from math import ceil
w=Path('p16');old=Path('p14')
z=pd.read_csv(w/'locked.csv.gz');z=z[z.M.notna()&(z.M!=0)].copy()
z['y']=(z.M>0).astype(int);z['err']=(z.y-z.p)**2;z['gain']=(z.y-z.freq)**2-z.err
stats=[];bands=[];roses=[];changes=[];year=[];ranks=[]
@lru_cache(None)
def draws(n,L):
 rng=np.random.default_rng(1600+L)
 b=((rng.integers(0,n,(10000,ceil(n/L),1))+np.arange(L))%n).reshape(10000,-1)[:,:n]
 return np.stack([(b==j).sum(1) for j in range(n)],1).astype(float)
def band(name,s,other=None):
 def agg(x):
  x=x.groupby(level=0).mean()
  return x.groupby(x.index.str[:7]).agg(['sum','count']).reindex(pd.period_range('2024-01','2026-10',freq='M').astype(str),fill_value=0)
 def avg(x,b):
  t=b@x['count'].values
  return (b@x['sum'].values)/np.where(t>0,t,np.nan)
 u=agg(s);v=agg(other) if other is not None else None
 def go(b):
  return avg(u,b)-(avg(v,b) if v is not None else 0)
 for L in (3,6):
  boot=go(draws(len(u),L));q=np.nanquantile(boot,[.005,.995])
  bands.append([a,ix,name,L,go(np.ones(len(u))),*q,*[go((~u.index.str.startswith(k)).astype(float)) for k in ['2024','2025','2026']],np.isnan(boot).sum()])
def metric(kind,tag,t,y,p,base):
 y=np.array(y,dtype=int);p=np.asarray(p);t=np.array(t)
 wt=1/pd.Series(t).map(pd.Series(t).value_counts()).values;wt/=wt.sum()
 down=p<.5;up=~down;hit=down&(y==0);false=down&(y==1)
 u=wt@(up*y)/(wt@y);d=wt@hit/(wt@(1-y))
 err=(p-y)**2
 stats.append([a,ix,kind,tag,len(y),len(np.unique(t)),wt@err,wt@((np.asarray(base)-y)**2-err),(u+d)/2,u,d,sum(y),sum(hit),sum(false),int(sum(1-y))])
def baskets(g):
 p=dict(np.load('priv2/'+a+'.npz'));names=np.load('pannelli/'+a+'.npz')['names']
 ids=pd.Index(p['names']).get_indexer(names);assert (ids>=0).all()
 nd=p['dates'];rr=p['X']; bn=p['bits'][:-1]&1>0
 masks={}
 for i in np.unique(rr[:,-1]).astype(int):
  cols=np.flatnonzero(rr[:,-1]==i); lookup=np.zeros((len(ids),90));lookup[rr[cols,1].astype(int)]=bn[:,cols].T
  masks[i]=lookup[ids]
 s=pd.read_csv(old/(a+'_samples.csv.gz'))
 s=s[s['index']=='all'][['t','cluster','members']]
 v=g.reset_index().merge(s,on=['t','cluster'],validate='1:1',how='left')
 W=[]
 for r in v.itertuples():
  i=nd.searchsorted(r.date,side='right')-1;assert i>=0
  W.append(masks[i][np.fromstring(r.members,sep=';',dtype=int)].mean(0))
 W=np.stack(W)
 for t in v.t.unique():
  u=v.t.values==t;W[u]/=W[u].sum(0).clip(1e-14)
 y=(v.Y.values>0).astype(float);err=lambda k:(v['p'+k].values-y)**2
 for b,c in [('D','onlyM'),('C','onlyM'),('onlyR','S'),('D','S')]:
  diff=W.T@(err(b)-err(c))/W.sum(0)
  for j,x in enumerate(diff):roses.append([a,j,b+'-'+c,int(round(W[:,j].sum())),x])
for a in ['TR','USA','EU']:
 G=pd.read_csv(old/(a+'_locked.csv.gz'))
 for ix in ['all','ex']:
  f=z[(z.area==a)&(z.ix==ix)].copy();weekly=f[f.cal=='W']
  q=weekly[weekly.model=='full'].set_index('date')
  def summarize(kind,tag,d):metric(kind,tag,d.index,d.y,d.p,d.freq)
  for k,d in weekly.groupby('model'):
   d=d.set_index('date');summarize('model',k,d)
   if k!='full':band(k+'-full',d.err-q.err)
  for k,p in [('freq',q.freq),('mean',q.p0),('flat',q.p*0+.5)]:
   metric('model',k,q.index,q.y,p,q.freq);band(k+'-full',(p-q.y)**2-q.err)
  for k in ['high','wide']:
   for j in [0,1]:
    d=q[q[k]==j];summarize('regime',k+str(j),d);band(k+str(j),d.gain)
   band(k+'1-0',q[q[k]==1].gain,q[q[k]==0].gain)
  for yr,d in q.groupby(q.index.str[:4]):summarize('year',yr,d)
  dd=f[f.cal!='W'].copy();dd['week']=pd.to_datetime(dd.date).dt.to_period('W').dt.start_time.dt.strftime('%Y-%m-%d')
  for k,d in dd.groupby('cal'):
   d=d.set_index('date');summarize('day',k,d);band('day'+k,d.gain)
  j=dd.pivot(index='week',columns='cal',values='gain').dropna()
  band('Fri-others',j['4']-j[list('0123')].mean(axis=1))
  year.append([a,ix,len(j),j['4'].mean(),j[list('0123')].mean(axis=1).mean(),(pd.to_datetime(q.index).weekday==4).sum()])
  g=G[(G['index']==ix)&(G.h==2)&G.Y.notna()&(G.Y!=0)].copy().set_index('date')
  y=(g.Y>0).astype(int)
  for k in ['D','C','onlyM','mean','onlyR','S']:
   metric('group',k,g.index,y,g['p'+k],g.pD)
  for b,c in [('D','onlyM'),('mean','onlyM'),('C','onlyM'),('onlyR','S'),('D','S')]:
   pb=g['p'+b];pc=g['p'+c]
   band(b+'-'+c,(pb-y)**2-(pc-y)**2)
   new=(pb>=.5)&(pc<.5);lost=(pb<.5)&(pc>=.5)
   changes.append([a,ix,b,c,(new&(y==0)).sum(),(new&(y==1)).sum(),(lost&(y==0)).sum(),(lost&(y==1)).sum()])
  assert np.allclose(g.fR+g.fM,g.fS) and np.allclose(g.fR+g.fM0,g.fonlyR)
  assert g.groupby(level=0).fM.nunique().max()==1
  r1=g.groupby(level=0).fR.rank();r2=g.groupby(level=0).fS.rank()
  ranks.append([a,ix,len(g),int((r1!=r2).sum()),g.groupby(level=0).fonlyM.nunique().max()])
  if ix=='all':baskets(g)
for file,data,cols in [('metrics',stats,'area ix scope model n weeks brier gain BA up down rises hits false falls'),('bands',bands,'area ix compare L gain lo hi omit24 omit25 omit26 undefined'),('baskets',roses,'area basket compare weeks gain'),('changes',changes,'area ix base test new_hits new_false lost_hits removed_false'),('calendar',year,'area ix full_weeks friday other n_friday'),('ranks',ranks,'area ix n changed unique_onlyM')]:
 pd.DataFrame(data,columns=cols.split()).to_csv(w/(file+'.csv'),index=False)
