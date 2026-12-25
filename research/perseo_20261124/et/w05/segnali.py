from pathlib import Path
import numpy as np,pandas as pd,sys,warnings,os
sys.path.insert(0,'W03')
from ranking import feature,rank
warnings.filterwarnings('ignore',category=RuntimeWarning)
m=sys.argv[1]
P=Path('W05')/m;P.mkdir(exist_ok=True)
T=Path('et209')/('' if m=='TR' else m)
raw=np.load('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')
d=pd.DatetimeIndex(raw['dates'])
D=pd.DatetimeIndex(np.load('tmp12/prices_'+m+'.npz')['dates'])
o=d.get_loc(D[0]);n=len(D)
assert np.array_equal(d[o:o+n],D) and d.is_monotonic_increasing and d.is_unique
x=np.log(raw['close'][:o+n])
hs=np.flatnonzero(~D.to_period('M').duplicated())[:-1]+1+o
z=np.load(T/'scelte.npz');ids=z['ids']; masks=np.vstack([np.ones(x.shape[1],bool),np.load('et182/disegno/mask_'+m+'.npy')])[ids]
assert len(hs)==82 and np.array_equal(z['hs'],hs[27:])
# Input al fit delimitato fisicamente dalla vigilia. Memorizza solo statistiche di gruppi maturi.
def plan(X,h,cache):
 g=[];u=[];last=0
 for j in hs:
  if j+26>h:break
  if j not in cache:
   ok,F,_=feature(X[j-127:j]);y=X[j+21]-X[j];a=ok&np.isfinite(y)
   if a.sum()<=10:cache[j]=None
   else:
    B=F[a]-F[a].mean(0);cache[j]=(B.T@B/a.sum(),B.T@rank(y[a])/a.sum())
  if cache[j] is None:continue
  G,U=cache[j];g.append(G);u.append(U);last=j+21
 assert last<=h-5
 if len(g)<12:return None
 b=np.linalg.solve(np.mean(g,0)+.1*np.eye(9),np.mean(u,0))
 ok,F,_=feature(X[h-127:h]);s=F@b
 order=np.argsort(-np.where(ok,s,-np.inf),kind='stable')
 pairs=np.array([order[mask[order]][:2] for mask in masks])
 assert ok[pairs].all() and (pairs[:,0]!=pairs[:,1]).all()
 return pairs,last,len(g),b
cache={};pairs=[];fit=[];rng=np.random.default_rng(550)
for i,h in enumerate(hs):
 t=plan(x[:h],h,cache)
 if t is None:continue
 pair,last,ng,b=t
 # Doppio ricalcolo senza cache su prefisso e futuro sostituito
 alt=x[:h+27].copy();alt[h:]=rng.normal(size=alt[h:].shape)
 for X in (x[:h],alt):
  c,k,ng2,b2=plan(X,h,{})
  assert np.array_equal(c,pair) and k==last and ng==ng2 and np.allclose(b,b2,rtol=0,atol=1e-12)
 if i>=27:assert np.array_equal(pair,z['pairs'][i-27,z['models'].tolist().index('R')])
 pairs.append(pair);fit.append([d[h],d[h-1],d[last],h-last,ng])
pairs=np.stack(pairs)
assert len(pairs)==(68 if m=='EU' else 69)
I=hs[-len(pairs):];E=np.r_[I[1:],o+n-1]
ticks=np.concatenate([np.arange(i,e,5) for i,e in zip(I,E)])
month=I.searchsorted(ticks,'right')-1
# costruire i segnali nel solo intervallo di prezzi concluso a h-1
def signals(X,h,pp,w0):
 v=X[h-127:h];assert len(v)==127
 r=np.diff(v[-64:],axis=0)
 def breadth(k):
  q=v[-1]-v[-1-k];return (q[np.isfinite(q)]>0).mean()
 a,b=breadth(21),breadth(63);r0=np.nanmean(r,1)
 fast,slow=[np.nanstd(r0[-k:],ddof=1)*np.sqrt(252) for k in [21,63]]
 Y=r[:,pp];valid=np.isfinite(Y).all(2)
 def corr(g):
  u,y=np.where(g[:,:,None],Y,0.).transpose(2,0,1);N=g.sum(0)
  return (N*(u*y).sum(0)-u.sum(0)*y.sum(0))/np.sqrt((N*(u*u).sum(0)-u.sum(0)**2)*(N*(y*y).sum(0)-y.sum(0)**2))
 rho=np.where(valid.sum(0)>=45,corr(valid),np.nan)
 down=valid&(r0[:,None]<0);neg=np.where(down.sum(0)>=15,corr(down),np.nan)
 rr=np.where(valid,Y[:,:,0]*w0+Y[:,:,1]*(1-w0),np.nan)
 sigma=np.where(valid.sum(0)>=30,np.nanstd(rr,0,ddof=1)*np.sqrt(252),np.nan)
 def trend(k):
  p=(v[-1]-v[-1-k])[pp];return p[:,0]*w0+p[:,1]*(1-w0)
 t1,t2=trend(21),trend(63)
 votes=int((a+b)<1)+int(fast>.20 and fast>slow)+(~((t1>=0)&(t2>=0))).astype(int)
 return np.column_stack([rho,neg,sigma,t1,t2,votes,np.tile([a,b,fast,slow],(len(w0),1))])
# replica del peso ET209, da open e close già chiusi
op=raw['open']
def weights(X,O,h,pp):
 mv=np.clip(np.log(O[h-63:h][:,pp]/np.exp(X[h-64:h-1][:,pp])),-.1,.1)+np.clip(np.log(np.exp(X[h-63:h][:,pp])/O[h-63:h][:,pp]),-.1,.1)
 ok=np.isfinite(mv).all(2);u=np.where(ok[:,:,None],mv,0.).sum(0);diff=u[:,0]-u[:,1]
 fav=np.where((ok.sum(0)>=50)&(abs(diff)>=1e-12),np.sign(diff),0)
 v=X[h-1,pp]-X[h-np.array([22,64,127])[:,None,None],pp]
 strong=np.isfinite(v).all((0,2))&(((v[:,:,0]-v[:,:,1])[[0,2]]*fav)>0).all(0)
 return np.where(strong,.5+.25*fav,np.where(fav==0,.5,np.where(fav>0,2/3,1/3)))
w=np.array([weights(x[:h],op[:h],h,pp) for h,pp in zip(I,pairs)])
S=[]
for h,j in zip(ticks,month):
 s=signals(x[:h],h,pairs[j],w[j]);S.append(s)
 alt=np.vstack([x[h-127:h],rng.normal(size=(5,x.shape[1]))])
 assert np.allclose(s,signals(alt,127,pairs[j],w[j]),equal_nan=True)
 if h==I[j]:
  assert np.array_equal(w[j],weights(alt,np.vstack([op[h-127:h],np.zeros((5,x.shape[1]))]),127,pairs[j]))
S=np.stack(S);assert len(I)==(68 if m=='EU' else 69)
pd.DataFrame(fit,columns='piano prezzi fine_fit distanza gruppi'.split()).to_csv(P/'fit.csv',index=False)
np.savez_compressed(P/'segnali.npz',pairs=pairs,I=I-o,E=E-o,ticks=ticks-o,month=month,ids=ids,w=w,S=S)
print(m,len(I),len(ticks),pairs.shape,'allineato e verificato',flush=True)