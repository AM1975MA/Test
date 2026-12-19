import sys
sys.path.insert(0,'et164')
from build import prices, load
from pathlib import Path
import numpy as np,pandas as pd
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
from scipy.sparse import csr_matrix
from sklearn.metrics import adjusted_rand_score
D=Path('et165')
def center(x):
 return np.nan_to_num(x-np.nanmean(x,0))
def group(x,w):
 a=(w@np.nan_to_num(x).T).T;b=(w@np.isfinite(x).astype(float).T).T
 return a/np.where(b>0,b,np.nan)
def part(r,fam):
 u,inv,cnt=np.unique(fam,return_inverse=True,return_counts=True)
 W=csr_matrix((1/cnt[inv],(inv,np.arange(len(inv)))))
 a=group(r,W);m=np.nanmean(a,1)
 v=center(a);b=center(m[:,None])
 v-=b*((b.T@v)/(b.T@b).clip(1e-12))
 v/=np.linalg.norm(v,axis=0).clip(1e-10)
 corr=v.T@v
 dist=np.sqrt(np.maximum(0,2-2*corr));np.fill_diagonal(dist,0)
 k=round(np.sqrt(len(u)))
 lab=fcluster(linkage(squareform(dist,checks=False),method='ward'),k,criterion='maxclust')
 count=np.bincount(lab);big=np.where(count>=4)[0]
 if len(big)<2:big=np.argsort(count)[-2:]
 use=np.isin(lab,big)
 if not use.all():
  lab[~use]=big[np.column_stack([corr[~use][:,lab==j].mean(1) for j in big]).argmax(1)]
 g=np.unique(lab,return_inverse=True)[1][inv]
 w=csr_matrix((1/cnt[inv],(g,np.arange(len(g)))))
 return g,w
def pc(a,start):
 # PCA fitted only on dates preceding the plan, then reconstruct each instrument.
 h=a[:start];mu=np.nanmean(h,axis=0);sd=np.nanstd(h,axis=0).clip(1e-9)
 z=np.nan_to_num((a-mu)/sd)
 c=z[:start].T@z[:start]
 val,U=np.linalg.eigh(c);U=U[:,::-1];val=val[::-1]
 out=[]
 for k in (1,3):
  q=U[:,:k]
  out.append((z[start-10:]@q)@q.T)
 return out,[val[:k].sum()/max(val.sum(),1e-10) for k in (1,3)]
def sums(x,h,L):
 a=np.cumsum(np.vstack([np.zeros((1,x.shape[1])),np.nan_to_num(x)]),axis=0)
 return (a[h:]-a[:-h])[-L:]
def calc(x,z,br,L):
 sig=np.nanstd(x[:-L+1],axis=0).clip(1e-8)
 a=sums(x,5,L)/sig/np.sqrt(5);b=sums(x,21,L)/sig/np.sqrt(21)
 accel=a-sums(x[:-5],5,L)/sig/np.sqrt(5)
 features=[a,b,accel,*br,a*br[1]]
 for p in z:
  m=sums(p,5,L)/np.sqrt(5)
  features.extend([m,m-sums(p[:-5],5,L)/np.sqrt(5)])
 return np.stack(features,-1)
def run(m):
 f=load('forecast');f=f[f.ok&(f.market==m)]
 days,names,o,c,v=prices(m)
 c[c<=0]=np.nan
 r=np.diff(np.log(c),axis=0,prepend=np.nan)
 dates=sorted(f.date.unique());rows=[];prev=None
 for j,dt in enumerate(dates):
  p=f[f.date==dt].sort_values('ticker');ids=names.get_indexer(p.ticker)
  i=days.get_loc(dt);d=np.load(f'et164/{m}{j}.npz');N=len(ids);L=len(d['day'])//N
  assert np.array_equal(ids,d['tick'][:N]) and d['day'][0]==i
  a=r[:i+L-1,ids];fam=p.family_id.to_numpy()
  g,w=part(a[:i],fam);K=w.shape[0]
  assert K>=3
  lab=pd.Series(g,index=ids)
  if prev is None:ari=np.nan
  else:
   common=lab.index.intersection(prev.index);ari=adjusted_rand_score(prev.loc[common],lab.loc[common])
  prev=lab
  G=group(a,w);weights=w.toarray().sum(1)
  def market(x):
   den=np.isfinite(x)@weights
   return (np.nan_to_num(x)@weights)/np.where(den>0,den,np.nan)
  mkt=market(G);between=G-mkt[:,None];within=a-G[:,g]
  zs,ratio=pc(between,i);zi=[np.zeros((L+9,N)) for _ in range(2)];var=[]
  for k in range(K):
   ix=np.where(g==k)[0];t,b=pc(within[:,ix],i)
   for l in range(2):zi[l][:,ix]=t[l]
   var.append(b)
  # Diffusion and dispersion, only information through the previous close.
  rel=a-mkt[:,None];u=rel[-(L+9):]
  def share(x):return group(np.where(np.isfinite(x),np.sign(x),np.nan),w)
  one=share(u[-L:])
  h=np.lib.stride_tricks.sliding_window_view(u,5,axis=0).sum(-1)
  five=share(h)
  disp=np.sqrt(np.maximum(0,group(h[-L:]**2,w)-group(h[-L:],w)**2))
  br=[one,five[-L:],five[-L:]-five[:-5],disp]
  B=calc(between,zs,br,L);I=calc(within,zi,[b[:,g] for b in br],L)
  Y=d['Y'][:,0].reshape(L,N);gy=group(Y,w)
  observed=(w@np.isfinite(Y).T.astype(float)).T>=weights*.6
  gy[~observed]=np.nan
  yb=gy-market(gy)[:,None];yi=Y-gy[:,g]
  vol=np.nanstd(a[:i],axis=0);beta=d['coef'][:,1]
  assert np.nanmax(abs(yb[:,g]+yi+market(gy)[:,None]-Y))<1e-9
  np.savez(D/f'{m}{j}.npz',B=B.astype('f'),I=I.astype('f'),yb=yb,yi=yi,g=g,tick=ids,risk=np.column_stack([vol,beta]),first=i,weights=weights)
  rows.append([j,dt,N,K,ari,*ratio,*np.mean(var,0),np.isfinite(yb).sum(),np.isfinite(yi).sum(),L])
  if j%15==0:print(m,j,K,flush=True)
 pd.DataFrame(rows,columns='j date N groups ARI inter1 inter3 intra1 intra3 scoredB scoredI L'.split()).to_csv(D/f'calendar_{m}.csv',index=False)
if __name__=='__main__':run(sys.argv[1])
