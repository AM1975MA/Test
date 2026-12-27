"""Ricostruzione delle coppie W17 sulle maschere W19. Eseguire dalla radice di replica."""
from pathlib import Path
import numpy as np,pandas as pd,os,sys,json,inspect,warnings,time,hashlib
from functools import lru_cache
from types import SimpleNamespace as NS
from scipy.stats import rankdata
import multiprocessing as mp
warnings.filterwarnings('ignore',category=RuntimeWarning)
root=Path.cwd()
W=root/'W19/privato'
R=root/'W17/privato'
sys.path[:0]=[str(root/'W10'),str(root/'D2/et182')]
import ranking,conto,pesi
os.chdir(root/'D2')
import model,select182 as sel
from layers import apply,Recipe
M=sel.M
groups=['FULL']+[f'{j:02}{c}' for j in range(1,16) for c in 'AB']
with np.load(W/'universi.npz') as z:U={k:z[k] for k in z}
tags=[k.split('_')[-1] for k in U if k.startswith('FULL_TR_')]
allcat=pd.read_csv(R/'universo.csv',keep_default_na=False)
src=inspect.getsource(ranking.feature)
src=src[:src.index(' return ok')]+ ' return ok,np.column_stack(z)'
exec(src)
def hist(m):
 raw=sel.carica(m,base=True)
 d=pd.DatetimeIndex(raw['dates']);ds=pd.DatetimeIndex(np.load('tmp/prices_'+m+'.npz')['dates'])
 o=d.get_loc(ds[0]);assert d[o:o+len(ds)].equals(ds)
 l=np.log(raw['close']);lr=np.diff(l,axis=0,prepend=np.nan)
 mom=np.clip(np.log(raw['open'][1:]/raw['close'][:-1]),-.1,.1)+np.clip(np.log(raw['close'][1:]/raw['open'][1:]),-.1,.1)
 M0=np.flatnonzero(~ds.to_period('M').duplicated())
 hs=M0[:-1]+1+o
 feats=[]
 for h in hs:
  ok,X=feature(l[h-127:h])
  # L'esito a 21 sedute entra nelle statistiche solo a maturazione.
  y=l[h+21]-l[h] if h+21<len(l) else np.full(l.shape[1],np.nan)
  feats.append((ok,X,y))
 t=allcat[allcat.market==m].reset_index(drop=True)
 names=pd.Index(raw['names']);n=len(names);assert np.array_equal(t.ticker,names)
 fam=pd.factorize(t.family)[0];ords=sel.ranks(m,fam,names)
 p=pd.read_csv('et12/dati/piani.csv',float_precision='round_trip').query("market==@m and date<'2026-11-02'").reset_index(drop=True)
 ix=ds.get_indexer(pd.to_datetime(p.date));assert (ix>=0).all() and (p.known<p.date).all() and (p.prior.fillna('')<p.date).all()
 okmask={}
 for dt,g in fc[fc.market==m].groupby('date'):
  assert dt==p[p.date.str[:7]==dt[:7]].date.min()
  k=d.get_loc(dt);g=g.set_index('ticker').loc[names]
  a=lr[k-63:k];good=np.isfinite(a[:,g.position.values>0]).sum(1)>=10
  ok=np.isfinite(a)&good[:,None]
  okmask[dt[:7]]=(ok.sum(0)>=42)&(ok[-21:].sum(0)>=14)
 def momentum(h,avail):
  per=d[h].to_period('M')
  i=d[:h].searchsorted((per-6).start_time)-1;j=d[:h].searchsorted(per.start_time)-1
  assert 0<=i<j<h
  valid=avail&np.isfinite(l[i])&np.isfinite(l[j]);ii=np.where(valid)[0]
  return ii[np.lexsort((names.values[ii],-raw['close'][j,ii]/raw['close'][i,ii]))]
 events=[];start=ds.get_loc('2022-01-03')
 for e,row in enumerate(p.itertuples()):
  if pd.isna(row.a):continue
  k=ix[e];end=ix[e+1] if e+1<len(ix) else len(ds);h=k+o
  ra=ords[row.date[:7]];ha=lr[h-126:h]
  av=okmask.get(row.date[:7],np.isfinite(l[h-1])&(np.isfinite(ha).sum(0)>=100)).copy()
  init=names.get_indexer([row.origin_a,row.origin_b,row.a,row.b]);assert min(init)>=0
  fresh=av.copy()
  if k<start:av[init]=True
  adv=np.nanmedian(raw['volume'][h-63:h]*raw['close'][h-63:h],axis=0)
  rr=np.full(n,np.inf);rr[ra]=np.arange(len(ra))
  order=np.lexsort((np.arange(n),-np.nan_to_num(adv),rr));order=order[av[order]]
  mo=momentum(h,av) if k>=start else None
  if mo is not None and events and events[-1].row.date[:7]==row.date[:7]:mo=events[-1].mo
  events.append(NS(e=e,row=row,k=k,h=h,end=end,order=order,ra=ra,init=init,av=av,fresh=fresh,mo=mo))
 return NS(**{k:v for k,v in locals().copy().items() if k in 'm n names l lr mom fam ds d ix events o feats hs start M0'.split()},mom6=[momentum(h,feats[i][0]) for i,h in enumerate(hs)])
def ridge(b,keep):
 hist=[];pairs=[];betas=[];times=[];six=[];last=0
 for i,h in enumerate(b.hs):
  ok,F,_=b.feats[i];idx=np.where(keep&ok)[0]
  X=rankdata(F[idx],axis=0,nan_policy='omit')
  X=np.nan_to_num((X/np.nanmean(X,0)-1)*np.sqrt(3))
  while last<i and b.hs[last]+26<=h:
   j=b.hs[last];o,x,y=b.feats[last];ids,fx=mat[last]
   last+=1
   valid=np.isfinite(y[ids]);sz=valid.sum()
   if sz<=10:continue
   v=fx[valid]-fx[valid].mean(0)
   hist.append((v.T@v/sz,v.T@ranking.rank(y[ids[valid]])/sz,j+21))
  if i==0:mat=[]
  mat.append((idx,X))
  if len(hist)<12:continue
  G=np.mean([v[0] for v in hist],0);u=np.mean([v[1] for v in hist],0)
  beta=np.array([np.linalg.solve(G+t*np.eye(9),u) for t in [.1,.01,1.]])
  pp=idx[np.argsort(-X@beta.T,axis=0,kind='stable')[:2].T]
  assert pp.shape==(3,2) and hist[-1][2]<=h-5
  pairs.append(pp);betas.append(beta);times.append([h,hist[-1][2],len(hist)])
  r=b.mom6[i];six.append(np.tile(r[keep[r]][:2],(3,1)))
 return dict(I=np.array(times)[:,0]-b.o,pair=np.array(pairs),betas=np.array(betas),timing=np.array(times),six=np.array(six))
@lru_cache(120000)
def pair(m,h,end,a,c):
 b=H[m];l=b.l;sl=b.lr[h-63:end+b.o-1]
 r=sl[:,[a,c]];ok=np.isfinite(r).all(1);x,y=np.where(ok[:,None],r,0.).T
 def mov(t):
  s=np.r_[0.,np.cumsum(t)];return s[63:]-s[:-63]
 n=mov(ok);x1=mov(x);y1=mov(y)
 rho=(n*mov(x*y)-x1*y1)/np.sqrt((n*mov(x*x)-x1*x1)*(n*mov(y*y)-y1*y1))
 rho[n<45]=np.nan
 v=l[h-1,[a,c]]-l[h-1-np.array([21,63,126])][:,[a,c]]
 return rho[0],(rho<.7).astype(np.uint8),v[:,0]-v[:,1]
@lru_cache(120000)
def fav(m,h,a,c):
 r=H[m].mom[h-64:h-1][:,[a,c]];r=r[np.isfinite(r).all(1)]
 s=r[:,0].sum()-r[:,1].sum()
 return .5 if len(r)<50 or abs(s)<1e-12 else 2/3 if s>0 else 1/3
def samecluster(b,e,keep,a,c):
 # Con legame completo la distanza massima nel gruppo deve essere ≤0,20.
 if not e.fresh[a] or not e.fresh[c]:return False
 ha=b.lr[e.h-126:e.h]
 p=ha[:,[a,c]];n=np.isfinite(p).sum(0)
 if n.min()<100:return False
 p=np.nan_to_num(p-np.nanmean(p,0));s=np.linalg.norm(p,axis=0)
 if min(s/np.sqrt(n-1))<=1.e-6 or p[:,0]@p[:,1]<.799999999*s.prod():return False
 ids,lab,_=sel.cluster_sample(ha,e.fresh&keep)
 z=dict(zip(ids,lab))
 return a in z and c in z and z[a]==z[c]
def histplan(b,keep):
 out={key:(np.zeros((1,len(b.ix),14)),np.zeros((1,len(b.ds)),np.uint8)) for key in ['D','NO_CLUSTER','M']}
 for plan,mode in out.values():plan[0,:,:2]=b.n
 fam=b.fam
 for e in b.events:
  k,h,row,order=e.k,e.h,e.row,e.order
  u,v,jj,hh=e.init;end=e.end
  opt=order[keep[order]]
  assert len(opt)>=2
  top=set()
  for a in e.ra[keep[e.ra]]:
   top.add(fam[a])
   if len(top)>=10:break
  q=[-1,-1]
  for i,t in enumerate([u,v]):
   if keep[t] and e.av[t]:q[i]=t
   else:
    al=opt[fam[opt]==fam[t]]
    if len(al):q[i]=al[0]
  for key,(plan,mode) in out.items():
   if k<b.start and key=='NO_CLUSTER':
    plan[0,e.e]=out['D'][0][0,e.e];mode[0,k:end]=out['D'][1][0,k:end];continue
   if key=='M' and k>=b.start:
    a,c=e.mo[keep[e.mo]][:2]
   else:
    chosen=q.copy()
    for i in [0,1]:
     if chosen[i]>=0:continue
     other=chosen[1-i]
     for trial in range(2):
      for t in opt:
       if other>=0 and fam[t]==fam[other]:continue
       if other>=0 and key=='D' and not trial and samecluster(b,e,keep,other,t):continue
       chosen[i]=t;break
      if chosen[i]>=0:break
    a,c=chosen
   assert min(a,c)>=0 and a!=c and keep[a] and keep[c]
   same=(a==u and c==v);wa=fav(b.m,h,a,c);applied=False
   if (key!='M' or k<b.start) and row.changed and same and keep[jj] and keep[hh] and e.av[jj] and e.av[hh]:
    rh=pair(b.m,h,end,jj,hh)[0]
    if not (rh>=.80 and np.isfinite(row.trend) and not (fam[jj] in top and fam[hh] in top)):
     a,c=jj,hh;applied=True
   rho,rm,cv=pair(b.m,h,end,a,c)
   cf=fam[a] in top and fam[c] in top
   reserve=rho>=.80 and not cf and pd.notna(row.trend)
   wa2=.5+np.sign(wa-.5)*.25 if np.isfinite(cv).all() and min(cv[[0,2]]*np.sign(wa-.5))>0 else wa
   plan[0,e.e]=[a,c,wa,wa2,reserve,same,applied,cf,np.nan,np.nan,np.nan,np.nan,*list(b.l[h-1,[a,c]]-b.l[h-64,[a,c]])]
   mode[0,k:end]=rm
 return out
def scenario(job):
 group,tag=job;now=time.time()
 work=W/'piani'/group;work.mkdir(parents=True,exist_ok=True)
 for m in M:
  b=H[m];key=f'{group}_{m}_{tag}';keep=U[key]
  dest=work/(m+'_'+tag+'.npz')
  if dest.exists():continue
  if tag[0]=='F' and np.array_equal(keep,U[f'{group}_{m}_E{tag[1:]}']):
   src=work/(m+'_E'+tag[1:]+'.npz')
   if src.exists():os.link(src,dest);continue
  out=ridge(b,keep)
  for k,(p,v) in histplan(b,keep).items():
   out[k]=p;out[k+'_mode']=v
  if tag=='B' or (group=='FULL' and tag=='X123' and m=='TR'):
   d=R/group if tag=='B' else root/'W18/privato/esclusioni/W17/privato/T123'
   with np.load(d/f'{m}_ridge.npz') as old:
    for s in old.files:np.testing.assert_allclose(out[s],old[s],atol=1.e-10,rtol=0,err_msg=key+s)
   with np.load(d/f'{m}_fit.npz') as old:np.testing.assert_array_equal(out['six'],old['pair'])
   for k in ['D','NO_CLUSTER','M']:
    with np.load(d/f"{'W' if k!='M' else 'M'}_{m}_{'D' if k=='M' else k}.npz") as old:
     if not np.array_equal(out[k][:,:,:5],old['plan'][:,:,:5]):print(key,k,[(b.ds[b.ix[i]],out[k][0,i,:5],old['plan'][0,i,:5]) for i in np.where((out[k][0,:,:5]!=old['plan'][0,:,:5]).any(1))[0]][:4],flush=True)
     np.testing.assert_array_equal(out[k][:,:,:5],old['plan'][:,:,:5],err_msg=key+k)
     np.testing.assert_array_equal(out[k+'_mode'],old['mode'])
  tmp=dest.with_suffix('.tmp.npz')
  np.savez_compressed(tmp,**out)
  tmp.replace(dest)
 print(group,tag,round(time.time()-now,3),flush=True)
if __name__=='__main__':
 fc=sel.load_fc()
 H={m:hist(m) for m in M}
 print('pronto',flush=True)
 jobs=[(g,t) for t in tags for g in groups]
 scenario(('FULL','B'))
 scenario(('FULL','X123'))
 with mp.get_context('fork').Pool(int(os.getenv('JOBS',6))) as pool:
  list(pool.imap_unordered(scenario,jobs))

