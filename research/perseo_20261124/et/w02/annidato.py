"""Il processo legge un solo pannello di chiusure locali. Nessun input di risultati esterni."""
import numpy as np,pandas as pd,warnings,hashlib
from scipy.stats import rankdata
from pathlib import Path
warnings.filterwarnings('ignore',category=RuntimeWarning)
R=Path('W02');grid=[.01,.1,1.]
def rank(x):
 z=rankdata(x,nan_policy='omit')
 return np.nan_to_num((z/np.nanmean(z)-1)*np.sqrt(3))
def feature(x):
 r=np.diff(x,axis=0);ok=np.isfinite(x[-1])&(np.isfinite(r).sum(0)>=100)
 z=[x[-1]-x[-1-k] for k in (5,21,63,126)]
 z+=[np.nanstd(r[-21:],0),np.nanstd(r,0),x[-1]-np.nanmax(x[-63:],0),np.nanmean(np.minimum(r,0)**2,0)**.5,np.nanmean(r[-63:]>0,0)]
 return ok,np.column_stack([rank(np.where(ok,y,np.nan)) for y in z]),z[2]
def run(m,dates,x,cut=None,poison=False):
 if cut is not None:
  x=x.copy()
  if poison:x[cut:]=np.random.default_rng(42).normal(10,8,x[cut:].shape)
  else:x=x[:cut]
 P=[];H=[];F=[];I=[];V=[];cache=[];pending=[];k=0
 for h in np.flatnonzero(~dates.to_period('M').duplicated())+1:
  if dates[h].year<2020:continue
  if dates[h]>=pd.Timestamp('2026-11-02') or h>len(x):break
  while pending and pending[0][0]+26<=h:
   j,ok,B,p=pending.pop(0)
   assert j+21<=h-5
   y=x[j+21]-x[j];good=ok&np.isfinite(y)
   if good.sum()<=10:
    V.append([m,dates[j],dates[j+21],dates[h],good.sum(),'esclusa']);continue
   b=B[good];b=b-b.mean(0);z=rank(y[good])
   cache.append((j,b.T@b/len(b),b.T@z/len(b)))
   V.append([m,dates[j],dates[j+21],dates[h],good.sum(),'valida'])
   if p is not None:
    scores=np.array([np.corrcoef(rank(a[good]),z)[0,1] for a in p.T]);assert np.isfinite(scores).all()
    I.append((j,scores))
  beta=None;best=-1
  if len(cache)>=12:
   G=np.mean([v[1] for v in cache],0);q=np.mean([v[2] for v in cache],0)
   beta=np.stack([np.linalg.solve(G+a*np.eye(9),q) for a in grid],1)
   if len(I)>=12:
    best=np.argmax(np.mean([v[1] for v in I],0))
    for j,s in I:
     train=[a for a,_,_ in cache if a+26<=j]
     assert len(train)>=12 and max(train)+21<=j-5 and j+21<=h-5
     H.append([m,dates[h],dates[j],len(train),dates[max(train)+21],dates[j+21],j-max(train)-21,h-j-21,*s])
  F.append([m,dates[h],dates[h-1],len(cache),len(I),dates[cache[-1][0]+21] if cache else None,grid[best] if best>=0 else None])
  for r in (0,10):
   j=h+r
   if j>len(x) or dates[j]>=pd.Timestamp('2026-11-02'):break
   ok,B,mom=feature(x[j-127:j])
   pr=None if beta is None else B@beta
   if r==0:pending.append((j,ok,B,pr))
   if best<0:continue
   for name,v in [('M',np.nan_to_num(mom,nan=-1.e9)),('N',pr[:,best]),('R',pr[:,1])]:
    top=np.argsort(-np.where(ok,v,-np.inf),kind='stable')[:10]
    assert ok[top].all()
    if name=='N' and r==0:old=top[:2]
    action=r==0 or (name=='N' and not np.isin(old,top).any())
    P.append([m,dates[j],dates[j-1],name,r,int(action),*top[:2],int(ok.sum()),hashlib.sha256(np.where(ok,v,-np.inf).tobytes()).hexdigest()])
 return P,H,F,V
if __name__=='__main__':
 allp=[];allh=[];allf=[];allv=[];check=[]
 for m in ['TR','USA','EU']:
  z=np.load('inputs/Perseo_F29/frozen/corrette/'+m+'.npz');d=pd.DatetimeIndex(z['dates']);assert d.is_unique and d.is_monotonic_increasing
  x=np.log(z['close']);p,h,f,v=run(m,d,x)
  for yr in [2022,2023,2024,2025,2026]:
   for month in ([3,10] if yr in (2022,2026) else [1,6]):
    cut=d.searchsorted(pd.Timestamp(yr,month,1))+11
    for poison in (False,True):
     pc,hc,fc,vc=run(m,d,x,cut,poison)
     if poison:pc=[a for a in pc if a[1]<=d[cut]];hc=[a for a in hc if a[1]<=d[cut]]
     assert pc==[a for a in p if a[1]<=d[cut]] and hc==[a for a in h if a[1]<=d[cut]]
     check.append([m,d[cut],poison,len(pc),len(hc),0])
  print(m,len(p),len(h),p[0],flush=True);allp+=p;allh+=h;allf+=f;allv+=v
 for nm,a,c in [('segnali',allp,'area data noto tipo offset esegui a b validi hash_score'),('interni',allh,'area data interna n_train ultimo_train fine_interna gap1 gap2 ic01 ic10 ic100'),('fold',allf,'area data noto fit validazioni ultimo_esito lambda'),('maturazioni',allv,'area data fine uso validi stato'),('tagli',check,'area data futuro_alterato punteggi finestre errori')]:
  pd.DataFrame(a,columns=c.split()).to_csv(R/(nm+'.csv'),index=False)
