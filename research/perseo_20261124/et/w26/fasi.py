"""W26C. Controllo esplorativo per segno del rendimento precedente del settore."""
from settori import *
import annidato as af
import multiprocessing as mp
a=pd.read_csv(P/'settori.csv.gz')
a=a[a.m21.notna()].copy()
a['flessione']=(a.m21<0).astype(float)
a['negativo']=a.flessione*a.H
a['positivo']=(1-a.flessione)*a.H
af.panel=a
af.loc=a.groupby(['area','g']).groups
af.specs={'prezzi':af.core+['flessione'],'fase':af.core+['flessione','negativo','positivo']}
with mp.get_context('fork').Pool(5) as pool:
 result=list(pool.imap(af.one,af.loc,chunksize=1))
rows=sum([r for r,l in result],[])
f=pd.DataFrame(rows,columns=['id','p0','p1','lambda0','lambda1']).set_index('id')
a=a[a.t>=24].join(f,validate='1:1')
assert a.p1.notna().all() and a.groupby(['area','g','t']).ngroups==3162
a['rid_mse']=(a.y-a.p0)**2-(a.y-a.p1)**2
a['insieme']=np.where(a.g=='FULL','intero','panieri')
a.to_csv(P/'stime_C.csv.gz',index=False,compression={'method':'gzip','mtime':0})
K=['area','insieme','mese','g']
q=a.groupby(K).rid_mse.mean().to_frame()
for j,k in enumerate(['positivo','negativo']):
 v=a[a.flessione==j].groupby(K+['H']).y.mean().unstack()
 q[k]=v[1]-v[0]
q=q.reset_index().groupby(K[:3]).mean(numeric_only=True).reset_index()
write(q,'mesi_fasi')
rng=np.random.default_rng(20261228)
idx=((rng.integers(0,34,(10000,6,1))+np.arange(6))%34).reshape(-1,36)[:,:34]
mult=np.array([np.bincount(h,minlength=34) for h in idx])
raw=[];z=[]
for (m,scope),v in q.groupby(['area','insieme']):
 assert len(v)==34
 for k in ['positivo','negativo','rid_mse']:
  x=v.sort_values('mese')[k].values
  for per,u in [('totale',x),('pre26',x[:24]),('2026',x[24:])]:
   raw.append([m,scope,k,per,np.isfinite(u).sum(),(u>0).sum(),np.nanmean(u),np.nanmedian(u)])
  if scope=='intero':continue
  z.append([m,k,np.nanmean(x),mult@np.nan_to_num(x)/(mult@np.isfinite(x))])
s=pd.DataFrame(raw,columns='area insieme misura periodo mesi vinti media mediana'.split())
write(s,'fasi')
bs=np.stack([r[-1] for r in z]);obs=np.array([r[-2] for r in z]);ok=np.isfinite(bs).all(0)
assert len(obs)==9 and ok.sum()>9500
sd=bs[:,ok].std(axis=1,ddof=1);crit=np.quantile(np.max(np.abs((bs[:,ok]-obs[:,None])/sd[:,None]),axis=0),.95)
ci=pd.DataFrame([[*r[:-1],ok.sum(),d,crit,r[-2]-d*crit,r[-2]+d*crit] for r,d in zip(z,sd)],columns='area misura media repliche se soglia inf sup'.split())
write(ci,'intervalli_fasi')
print(s[s.insieme=='panieri'].round(3).to_string(index=False))
print(ci.round(3).to_string(index=False))
