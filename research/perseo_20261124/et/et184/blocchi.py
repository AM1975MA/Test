"""Ricampionamento su mesi sincronizzati. Unità temporali comuni, nessuna indipendenza fra panieri."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
from comune import *
B=4000
areas=['TUTTI','TR','USA','EU']
def resample(n,h):
 rng=np.random.default_rng(20261221+h)
 idx=(rng.integers(0,n,(B,(n+h-1)//h,1))+np.arange(h))%n
 idx=idx.reshape(B,-1)[:,:n]
 counts=np.zeros((B,n));np.add.at(counts,(np.arange(B)[:,None],idx),1.)
 assert (counts.sum(1)==n).all()
 return np.vstack([np.ones(n),counts])
def paths(a,m,h):
 extra=[a[idc(s['aliases']['base']),:,j,C:] for j in [1,2,3]]
 x=np.ascontiguousarray(np.concatenate([a[:,:,0,C:],np.stack(extra)]))
 w=resample(58,h)
 x=x.reshape(-1,58).T.copy()
 med=np.empty((B+1,4,N+3))
 for i in range(0,B+1,32):
  block=w[i:i+32]
  y=(block@x).reshape(len(block),N+3,-1)
  for j,area in enumerate(areas):
   z=y if j==0 else y[:,:,m==area].copy()
   u=z.shape[-1]//2
   assert z.shape[-1]%2==0
   if j==0:z=z.copy()
   z.partition([u-1,u],axis=-1)
   med[i:i+len(block),j,:]=np.expm1(z[:,:,u-1:u+1]/Y).mean(-1)
 for j,area in enumerate(areas):
  np.testing.assert_allclose(np.median(a[:,:,0,0][:,universe(m,area)],axis=1),med[0,j,:N],rtol=0,atol=1e-12)
 return med
def testfamily(med,con,h):
 a=np.array([i for k,i,j in con]);b=np.array([j for k,i,j in con])
 d=med[:,:,a]-med[:,:,b]
 val=d[0];err=d[1:]-val
 sd=d[1:].std(axis=0,ddof=1);nz=sd>1e-11
 mx=(np.abs(err[:,:2])/np.where(nz[:2],sd[:2],np.inf)).max(axis=(1,2))
 c=np.quantile(mx,.95,method='higher')
 lo,hi=np.quantile(d[1:],[.025,.975],axis=0)
 out=[]
 for l,area in enumerate(areas):
  for i,(tag,ia,ib) in enumerate(con):
   v=val[l,i];se=sd[l,i]
   ok=nz[l,i] and l<2
   p=(1+np.sum(mx>=abs(v)/se))/(1+B) if ok else np.nan
   out.append([area,h,tag,v,lo[l,i],hi[l,i],v-c*se if ok else np.nan,v+c*se if ok else np.nan,p,nz[l,i],c])
 return pd.DataFrame(out,columns='area blocco contrasto delta lo hi simultLo simultHi pMax variabile critico'.split())
def runboot():
 assert seal()
 a,r,m=load('valid')
 prior=list(itertools.combinations(range(24),2))
 core=[(K[j]+' vs '+K[i],j,i) for i,j in prior]
 lay=[(code,idc(n) if sc=='base' else N+SC.index(sc)-1,idc(ref)) for layer,t,code,label,ref,n,sc in s['tests']]
 assert len(core)==276 and len(lay)==len(set(t[0] for t in lay))
 locks=json.loads((O/'scelte.json').read_text())
 focus=list(dict.fromkeys(['UNICA','E14','E0414','A00','B10','D00','S10',locks['TUTTI_58'],locks['ESTERI_58'],locks['TR_58'],locks['vincolo']]))
 c=[];l=[];b=[];e=[]
 for h in (6,3,12):
  med=paths(a,m,h);np.save(W/f'boot{h}.npy',med)
  print('ricampionato',h,flush=True)
  c.append(testfamily(med,core,h));l.append(testfamily(med,lay,h))
  x=med[:,:,:N];err=x[1:]-x[0]
  mx=np.ptp(err[:,:2],axis=2).max(1);crit=np.quantile(mx,.95,method='higher')
  for j,area in enumerate(areas):
   wins=x[1:,j]==x[1:,j].max(axis=1,keepdims=True)
   f=(wins/wins.sum(axis=1,keepdims=True)).mean(0)
   for ref in focus:
    delta=x[:,j]-x[:,j,idc(ref),None]
    lo,hi=np.quantile(delta[1:],[.025,.975],axis=0)
    for i,k in enumerate(K):
     if k==ref:continue
     v=delta[0,i]
     b.append([area,h,k,ref,v,lo[i],hi[i],v-crit if j<2 else np.nan,v+crit if j<2 else np.nan])
   for i,k in enumerate(K):
    e.append([area,h,k,f[i],x[0,j,i],*np.quantile(x[1:,j,i],[.025,.975]),crit if j<2 else np.nan])
 save(pd.concat(c),'coppie.csv');save(pd.concat(l),'test_layer.csv')
 save(pd.DataFrame(b,columns='area blocco modello ref delta lo hi simultLo simultHi'.split()),'confronti_190.csv.gz')
 save(pd.DataFrame(e,columns='area blocco modello quotaPrimo med lo hi margine190'.split()),'bootstrap.csv')
if __name__=='__main__':runboot()
