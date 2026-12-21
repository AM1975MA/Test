"""Confronti su tre conti distinti e sulle 90 terne già definite da ET182–183."""
from pathlib import Path
import numpy as np,pandas as pd
H=Path(__file__).resolve().parent;P=H.parent/'tmp190';O=H/'out'
M=['USA','EU','TR'];EPS=1.e-12
def save(a,path):pd.DataFrame(a).to_csv(path,index=False,float_format='%.13g')
def load():
 z=[np.load(P/f'conti_{m}.npz') for m in M];r=z[0]['r'];tags=z[0]['labels']
 assert np.array_equal(r,np.r_[np.arange(71,101),np.arange(171,201),np.arange(271,301),0])
 for a in z:
  assert np.array_equal(r,a['r']) and np.array_equal(tags,a['labels']) and list(a['SC'])==['base','cost','lag','joint']
  assert a['giorni'][a['mesi'][24]]=='2024-01-02' and a['giorni'][-1]=='2026-11-02'
 return np.stack([a['y'] for a in z]),r,tags
def stats(y,h):
 k=9 if h==34 else 0
 v=y[...,k];dd=y[...,k+1];d=v-v[:,:,:1];loss=dd-dd[:,:,:1]
 log=y[:,:,:,0,75-h:75];extra=log-log[:,:,:1]
 resid=extra.sum(3)-np.maximum(np.sort(extra,axis=3)[...,-3:],0.).sum(3)
 parts={'punto':d[...,0]>=.01-EPS,'rischio':loss.max(-1)<=.01+EPS,'stress':d[...,1:].min(-1)>=-EPS,'treMesi':resid>EPS,'F7':v[:,:,:,0]>=v[:,:,1:2,0]-EPS}
 ok=np.all(np.array(list(parts.values())),axis=0)
 assert (ok[:,:,5]==(ok[:,:,5]&(d[:,:,5,0]>EPS))).all()
 return v,dd,d,loss,parts,ok
def run():
 x,r,L=load();assert x.shape==(3,91,8,4,81)
 rng=np.random.default_rng(20261221)
 ix=np.arange(90).reshape(1,3,30)
 a=rng.permuted(np.broadcast_to(ix,(10000,3,30)),axis=-1).reshape(10000,90)
 b=rng.permuted(np.broadcast_to(ix,(10000,3,30)),axis=-1).reshape(10000,90)
 def perm(t):
  scores=(t[0,a]&t[1,b]&t[2,:90]).sum(1)
  return [scores.mean(),*np.quantile(scores,[.025,.975],method='inverted_cdf'),scores.min(),scores.max()]
 groups={'90':np.arange(90),'40%':np.arange(30),'60%':np.arange(30,60),'80%':np.arange(60,90),'catalogo':np.array([90])}
 ex={f'TR{r[j]}':np.array([j]) for j in (0,30,60)}
 rows=[];tri=[];same=[];direct=[];perms=[];private=[]
 for h in (34,58):
  v,dd,d,loss,parts,ok=stats(x,h);win=d[...,0]>EPS
  for i,m in enumerate(M):
   for j,tag in enumerate(L):
    for g,q in {**groups,**(ex if m=='TR' else {})}.items():
     med=lambda z:np.median(z[i,q,j],axis=0)
     c=med(v);ref=np.median(v[i,q,0],axis=0)
     reasons=' '.join(k for k,t in parts.items() if not t[i,q[0],j]) if len(q)==1 and j else ''
     row=dict(mesi=h,area=m,gruppo=g,n=len(q),strategia=tag,CAGR=c[0],delta=c[0]-ref[0],appaiato=med(d)[0],vince=int(win[i,q,j].sum()),pari=int((abs(d[i,q,j,0])<=EPS).sum()),DD=med(dd)[0],DDp90=np.quantile(dd[i,q,j,0],.90),eccessoDD=np.median(loss[i,q,j].max(-1)),costoDoppio=c[1],ritardo=c[2],combinato=c[3],deltaCombinato=c[3]-ref[3],peggiorDeltaStress=np.median(d[i,q,j,1:].min(-1)),**{k:int(t[i,q,j].sum()) for k,t in parts.items()},passa=int(ok[i,q,j].sum()),fallisce=reasons)
     if h==34:row.update(ordini=med(x)[0,11],stop=med(x)[0,14],spese=med(x)[0,13],interventi=med(x)[0,75],totaleInterventi=int(x[i,q,j,0,75].sum()),avvisi=med(x)[0,80])
     rows.append(row)
   for g,q in groups.items():
    for j,k in [(3,2),(5,0),(2,0),(3,0),(4,0),(6,0),(7,0)]:
     u=v[i,q,j,0];z=v[i,q,k,0];u1=dd[i,q,j,0];z1=dd[i,q,k,0]
     direct.append([h,m,g,L[j],L[k],np.median(u)-np.median(z),np.median(u-z),int((u-z>EPS).sum()),int((z-u>EPS).sum()),np.median(u1)-np.median(z1),np.median(v[i,q,j,3])-np.median(v[i,q,k,3])])
  for j,tag in enumerate(L):
   for g,q in groups.items():
    u=win[:,q,j].sum(0);p=ok[:,q,j].sum(0);s=parts['rischio'][:,q,j].sum(0)
    tri.append([h,g,len(q),tag,*np.bincount(u,minlength=4),*np.bincount(p,minlength=4),int((s==3).sum())])
    if j in [3,5]:
     k=2 if j==3 else 0
     same.append([h,g,tag,L[k],int((v[:,q,j,0]-v[:,q,k,0]>EPS).all(0).sum())])
   if j:
    for metric,t in [('vittorie',win[:,:,j]),('filtri',ok[:,:,j])]:
     perms.append([h,tag,metric,int(t[:,:90].all(0).sum()),*perm(t)])
   for w,id in enumerate(r[:-1]):
    private.append([h,id,tag,*win[:,w,j],*ok[:,w,j]])
 res=pd.DataFrame(rows)
 save(res,O/'conti.csv');save(res[(res.gruppo=='catalogo')&(res.mesi==34)],O/'cataloghi.csv')
 save(res[(res.area=='TR')&(res.gruppo.isin(ex))],O/'esempi_TR.csv')
 save(pd.DataFrame(tri,columns='mesi gruppo n strategia vince0 vince1 vince2 vince3 passa0 passa1 passa2 passa3 rischio3'.split()),O/'terne.csv')
 save(pd.DataFrame(direct,columns='mesi area gruppo strategia riferimento delta appaiato vittorie sconfitte deltaDD deltaCombinato'.split()),O/'componenti.csv')
 save(pd.DataFrame(same,columns='mesi gruppo strategia riferimento vince3'.split()),O/'componenti_terne.csv')
 save(pd.DataFrame(perms,columns='mesi strategia metrica osservato media q025 q975 minimo massimo'.split()),O/'permutazioni.csv')
 save(pd.DataFrame(private,columns='mesi id strategia vUSA vEU vTR pUSA pEU pTR'.split()),P/'esiti_terne.csv')
if __name__=='__main__':run()
