"""Finestra di disponibilità e segnali di fonte esterna. Non legge esiti di conto."""
import os,sys,glob,warnings
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[k]='1'
from pathlib import Path
import numpy as np,pandas as pd
from functools import lru_cache
from types import SimpleNamespace as NS
BASE=Path(__file__).resolve().parents[1]
F=BASE/'inputs/Perseo_F29/frozen'
sys.path[:0]=[str(BASE),str(F/'project/u92'),str(F/'project/u46')]
from bars import metadata
from universe import cluster_sample
from prova.rettifiche import carica
W=BASE/'tmp'
OUT=BASE/'et182/out';OUT.mkdir(exist_ok=True)
M=['USA','EU','TR']
BRANCH=['D','ORIG','MOM','NO_FAMILY','NO_CLUSTER','STRICT','NO_F7','AMPL','TOP2','NO_EQ']
def load_fc():
 f=pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(glob.glob('et119/out/forecast*.gz'))])
 assert f.ok.sum()==84278 and not f.duplicated(['market','date','ticker']).any()
 return f
def write(df,name):
 df.to_csv(OUT/name,index=False,float_format='%.13g',compression={'method':'gzip','mtime':0} if str(name).endswith('.gz') else None)
def ranks(m,fam,names):
 r=pd.concat([pd.read_csv(x) for x in sorted((F/'project/u76/results'/m).glob('CANDIDATI_*.csv.gz'))])
 assert (r.known<r.date).all() and (r.score_date<r.date).all()
 if m=='EU':
  a=pd.read_csv(F.parent/'results/calendar_eu.csv.gz')
  r=pd.concat([a,r[~r.date.isin(a.date)]],ignore_index=True)
 r=r[r.eligible & r['rank'].notna() & r.ticker.isin(names)].copy()
 return {dt:names.get_indexer(g.sort_values(['rank','ticker']).ticker) for dt,g in r.groupby(r.date.str[:7])}
def dense(m,ctrl=False):
 warnings.filterwarnings('ignore',category=RuntimeWarning)
 raw=carica(m);names=pd.Index(raw['names']);n=len(names)
 z=np.load(W/f'prices_{m}.npz');days=pd.DatetimeIndex(z['dates']);start=days.searchsorted('2022-01-03')
 hist=pd.DatetimeIndex(raw['dates']);offset=hist.get_loc(days[0]);assert hist[offset:offset+len(days)].equals(days)
 cl=raw['close'];op=raw['open'];vol=raw['volume'];l=np.log(cl)
 lr=np.diff(l,axis=0,prepend=np.nan)
 mom=np.clip(np.log(op[1:]/cl[:-1]),-.1,.1)+np.clip(np.log(cl[1:]/op[1:]),-.1,.1)
 cat=metadata(m).loc[names];fam=pd.factorize(cat.family)[0];assert fam.min()>=0
 ords=ranks(m,fam,names)
 p=pd.read_csv('et12/dati/piani.csv',float_precision='round_trip').query('market==@m')
 p=p[p.date<str(days[-1].date())].reset_index(drop=True)
 alg=load_fc().query('market==@m')
 fc={dt:a.set_index('ticker').reindex(names) for dt,a in alg.groupby(alg.date.str[:7])}
 ix=days.get_indexer(pd.to_datetime(p.date));assert (ix>=0).all() and (p.known<p.date).all()
 assert np.array_equal(ix,np.flatnonzero(z['events'][:-1]))
 full=np.ones((1,n),bool)
 masks=full if ctrl else np.vstack((full,np.load(W/f'mask_{m}.npy')))
 # Una esclusione completa per ciascuna famiglia dell'universo.
 if not ctrl: masks=np.vstack((masks,fam[None,:]!=np.unique(fam)[:,None]))
 swap=np.load(W/f'swap_{m}.npy') if not ctrl else None
 nd=len(masks); focus=1 if ctrl else 301
 layers=BRANCH[:1] if ctrl else BRANCH
 pack={k:np.zeros((nd if k=='D' else focus,len(p),14),float) for k in layers}
 modes={k:np.zeros((len(a),len(days)),np.uint8) for k,a in pack.items()}
 ops=[]
 for e,row in enumerate(p.itertuples()):
  k=ix[e]; end=ix[e+1] if e+1<len(ix) else len(days); h=offset+k
  if pd.isna(row.a):
   for a in pack.values():a[:,e,:2]=n
   continue
  d=row.date[:7];g=fc.get(d); ra=ords[d]
  avail=np.isfinite(cl[h-1]) & (np.isfinite(lr[h-126:h]).sum(0)>=100)
  if g is not None:
   avail=g.ok.to_numpy(bool)
   pred=g.p.to_numpy(float);sign=g.sign.to_numpy(float)
  else:pred=sign=np.full(n,np.nan)
  ha=lr[h-126:h]
  js,cs,_=cluster_sample(ha,avail)
  cid=np.arange(n)+n;cid[js]=cs
  u,v,jj,hh=names.get_indexer([row.origin_a,row.origin_b,row.a,row.b])
  assert min(u,v,jj,hh)>=0
  # U109 esprime una priorità di fonte esterna, conservata solo se ammissibile.
  # Prima del 2022 la copertura del donatore originario prevale sul filtro a 100 giornate.
  if k<start:avail[[u,v,jj,hh]]=True
  adv=np.nanmedian(vol[h-63:h]*cl[h-63:h],axis=0)
  rr=np.full(n,np.inf);rr[ra]=np.arange(len(ra))
  order=np.lexsort((np.arange(n),-np.nan_to_num(adv),rr))
  order=order[avail[order]];assert len(order)>=2
  alts={a:order[fam[order]==fam[a]] for a in [u,v]}
  mom63=l[h-1]-l[h-64]
  momo=order[np.argsort(-np.nan_to_num(mom63[order],nan=-1e8),kind='stable')]
  ampl=order[np.argsort(-np.nan_to_num(pred[order],nan=-1),kind='stable')] if g is not None else order
  strict=np.isfinite(cl[h-1])&(vol[h-1]>0)&(np.isfinite(lr[h-126:h]).sum(0)>=120)
  # Ordinamento relativo e prime dieci famiglie sono sempre rifatti sul filtro.
  sl=(lr[h-63:end+offset-1])
  @lru_cache(None)
  def pair(a,b):
   r=sl[:,[a,b]];ok=np.isfinite(r).all(1);x,y=np.where(ok[:,None],r,0.).T
   def mov(t):
    s=np.r_[0.,np.cumsum(t)];return s[63:]-s[:-63]
   z0=mov(ok);x1=mov(x);y1=mov(y)
   rho=(z0*mov(x*y)-x1*y1)/np.sqrt((z0*mov(x*x)-x1*x1)*(z0*mov(y*y)-y1*y1))
   rho[z0<45]=np.nan
   dif=l[h-1,[a,b]]-l[h-1-np.array([21,63,126])][:,[a,b]]
   cv=dif[:,0]-dif[:,1]
   turns=(rho<.7).astype(np.uint8)
   return rho[0],turns,cv
  @lru_cache(None)
  def fav(a,b):
   r=mom[h-64:h-1][:,[a,b]];r=r[np.isfinite(r).all(1)]
   s=r[:,0].sum()-r[:,1].sum()
   return .5 if len(r)<50 or abs(s)<1e-12 else 2/3 if s>0 else 1/3
  fj,fh=jj,hh
  for i,mask in enumerate(masks):
   jj,hh=(fj,fh) if i>=focus or ctrl else swap[i,e]
   possible=row.changed if i>=focus or ctrl else jj>=0
   orank=order[mask[order]]
   ranked=ra[mask[ra]]
   top=set()
   for t in ranked:
    top.add(fam[t])
    if len(top)>=10:break
   # Identità rilevanti e varianti autonome
   for typ in layers if i<focus else ['D']:
    if typ!='D' and (k<start or (typ=='NO_F7' and not possible)):
     pack[typ][i,e]=pack['D'][i,e];modes[typ][i,k:end]=modes['D'][i,k:end];continue
    opt=orank;ind=typ in ['ORIG','TOP2']
    if typ=='MOM':opt=momo[mask[momo]]
    if typ=='AMPL':opt=ampl[mask[ampl]]
    if typ=='STRICT':
     opt=opt[strict[opt]]
     if len(opt)<2:opt=orank
    chosen=[-1,-1]
    if not ind:
     for t,x in enumerate((u,v)):
      if mask[x] and avail[x] and (typ!='STRICT' or strict[x]):chosen[t]=x
     if typ!='NO_EQ':
      for t,x in enumerate((u,v)):
       if chosen[t]>=0:continue
       for y in alts[x]:
        if mask[y] and (typ!='STRICT' or strict[y]):chosen[t]=y;break
    for t in range(2):
     if chosen[t]>=0:continue
     other=chosen[1-t]
     for trial in range(2):
      for y in opt:
       if other>=0 and (other==y or (typ!='NO_FAMILY' and fam[y]==fam[other])):continue
       if other>=0 and not trial and typ not in ('NO_CLUSTER','TOP2') and cid[y]==cid[other]:continue
       chosen[t]=y;break
      if chosen[t]>=0:break
    a,b=chosen
    assert min(a,b)>=0 and a!=b and mask[a] and mask[b]
    # Conferme e riserva calcolate con il calendario ORIG dell'area.
    same=a==u and b==v
    wa=fav(a,b)
    applied=False
    if possible and typ!='NO_F7' and same and mask[jj] and mask[hh] and avail[jj] and avail[hh]:
     rh=pair(jj,hh)[0]
     if not (rh>=.80 and np.isfinite(row.trend) and not (fam[jj] in top and fam[hh] in top)):
      a,b=jj,hh;applied=True
    rho,rm,cv=pair(a,b)
    cf=(fam[a] in top and fam[b] in top)
    reserve=(rho>=.80 and not cf and pd.notna(row.trend))
    wa2=.5+np.sign(wa-.5)*.25 if np.isfinite(cv).all() and min(cv[[0,2]]*np.sign(wa-.5))>0 else wa
    # Verifica dei voti di fonte quando le identità coincidono, inclusi i piani della fase iniziale.
    if i==0 and typ=='D':
     ops.append((m,row.date,a==fj and b==fh,abs(wa2-row.weight_a)<1e-9,cf==row.confirm,reserve==row.risk,int((rm[:min(end,len(days)-1)-k]!=z['risk_mode'][k:min(end,len(days)-1)]).sum()),avail[u],avail[v],abs(fav(u,v)-row.w7)<1e-9))
    pack[typ][i,e]=[a,b,wa,wa2,reserve,same,applied,cf,pred[a],pred[b],sign[a],sign[b],mom63[a],mom63[b]]
    modes[typ][i,k:end]=rm
  if e%20==1:print(m,e,nd,flush=True)
 for typ in layers:
  np.savez_compressed(W/f'plans_{m}_{typ}.npz',ix=ix,plan=pack[typ],mode=modes[typ])
 if not ctrl:
  pd.DataFrame({'ticker':names,'family':fam,'ident':cat.family}).to_csv(W/f'families_{m}.csv',index=False)
 return pd.DataFrame(ops,columns='market date pair weight top risk mode_errors ok_a ok_b recomputed'.split())
if __name__=='__main__':
 from multiprocessing import Pool
 with Pool(3) as ex:ans=pd.concat(ex.starmap(dense,[(m,'ctrl' in sys.argv) for m in M]))
 write(ans,'parita_piani.csv');print(ans.groupby('market').sum(numeric_only=True))
