import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd,subprocess
from pathlib import Path
from scipy.special import expit
K=[0,1,2,3,5];areas=['TR','USA','EU'];pen=[.01,.1,1.]
def load(f):return dict(np.load(f))
def save(x,f):pd.DataFrame(x).to_csv(f+'.csv',index=False,float_format='%.14g')
def check(f):subprocess.run(['sha256sum','--quiet','-c',f+'.sha256'],check=True)
def source(m):
 r=load('priv2/'+m+'.npz');a=load('priv4/'+m+'.npz');q=load('privP/'+m+'_data.npz')
 S=a['calls'][:,0].astype(int);b=a['prev'];d=a['day'];ix,t=a['keys'].T;fam=r['X'][:,2].astype(int)
 assert np.array_equal(ix,r['X'][:,1]) and np.array_equal(t,r['X'][:,-1]) and np.array_equal(d,q['cut'][21:][t])
 assert np.all(S==np.where(a['score'][:,0]>=0,1,-1))
 A=(r['bits']&(1<<list(r['groups']).index('A2_dec')))!=0
 return r,a,q,S,b,d,ix,t,fam,A
def outcome(q,d,ix):
 v=q['v'][d:d+20,ix];assert len(v)==20
 o=q['o'][d,ix];y=q['c'][d+19,ix]/o-1
 return np.where((v>0).all(0)&np.isfinite(y)&(o>0),y,np.nan)
def ratio(a,b):return np.divide(a,b,out=np.zeros(np.broadcast(a,b).shape),where=b>1.e-12)
def build(m):
 r,a,q,S,b,d,ix,t,fam,A=source(m);score=a['score'][:,0]
 out=[];counts=[];top={}
 for j,dt in enumerate(q['cut'][21:]):
  ii=np.flatnonzero(t==j);i=ix[ii];p=b[ii];prior=np.full(len(ii),np.nan);new=S[ii]
  if j and q['cut'][20+j]+19<dt:
   h=p>=0;assert (t[p[h]]==j-1).all() and (ix[p[h]]==i[h]).all()
   prior[h]=outcome({s:q[s][:dt] for s in ('c','o','v')},q['cut'][20+j],i[h])
  sw=(p>=0)&(new!=S[p]);eligible=sw&(abs(prior)>=.03)&(prior*S[p]>0)
  counts.append(dict(area=m,j=j,date=r['dates'][j],cut=dt,n=len(ii),switch=sum(sw),eligible=sum(eligible),pairA=sum(eligible&A[-1,ii]&A[-1,p])))
  if not eligible.any():continue
  rows=ii[eligible];ids=i[eligible];side=S[rows];N=len(rows)
  ft=np.unique(fam[ii],return_inverse=True,return_counts=True);g=ft[1];wt=1/ft[2][g]
  def context(vals,ok):
   w=wt*ok;u=np.bincount(g,w*np.where(ok,vals,0));v=np.bincount(g,w)
   return ratio(u.sum()-u[g],v.sum()-v[g])[eligible]
  c=q['c'][dt-121:dt,i];v=q['v'][dt-121:dt,i]
  ret=np.diff(np.log(c),axis=0);ok=np.isfinite(ret)&(v[1:]>0);ret=np.where(ok,ret,0)
  sd=np.sqrt(ratio(np.sum(ret**2,axis=0),ok.sum(0))).clip(.0005)
  vol=sd[eligible]
  # Neighbours fixed using observations before the original decision, without the ETF family.
  u=np.where(ok,ret-ratio(ret.sum(0),ok.sum(0)),0);u=ratio(u,np.linalg.norm(u,axis=0))
  corr=u[:,eligible].T@u;valid=(ok[:,eligible].astype(float).T@ok>=80)&(g[eligible,None]!=g[None,:])&(corr>=.5)
  nbr=np.zeros_like(corr)
  for n,line in enumerate(np.where(valid,corr,-np.inf)):
   seen=set()
   for l in np.argsort(-line,kind='stable'):
    if not np.isfinite(line[l]) or len(seen)==10:break
    if g[l] in seen:continue
    seen.add(g[l]);nbr[n,l]=1
  base=dict(direction=side,margin=abs(score[rows]),oldmargin=abs(score[b[rows]]),shock=abs(prior[eligible]),vol=vol,rotation=np.full(N,sw.mean()))
  for L in [5,20]:
   rv=ret[-L:].sum(0);good=ok[-L:].all(0);rv=np.where(good,rv,0)
   base['own'+str(L)]=side*rv[eligible]/(vol*np.sqrt(L))
   base['market'+str(L)]=side*(context(rv>0,good)-.5)
  for k in K:
   # Only data through close d+k-1. Price at d+k never enters X.
   path={};peer={};available=np.ones(N,bool)
   if k:
    O=q['o'][dt,i];C=q['c'][dt:dt+k,i];V=q['v'][dt:dt+k,i]
    good=(V>0).all(0)&(O>0)&np.isfinite(O)&np.isfinite(C).all(0)&(C>0).all(0)
    available=good[eligible]
    z=np.where(good,np.log(C/O),0);w=z[:,eligible]*side/vol
    whole=np.vstack([np.zeros(N),w]);inc=np.diff(whole,axis=0);L=np.sqrt(k)
    path=dict(move=w[-1]/L,persist=np.sign(inc).mean(0),accel=inc[-1]-inc[0],
       recovery=(w[-1]-whole.min(0))/L,retreat=(whole.max(0)-w[-1])/L)
    breadth=context(z[-1]>0,good);peerw=nbr*good
    peer=dict(market=side*context(z[-1],good)/(vol*L),breadth=side*(breadth-.5),
       neighbour=side*ratio(peerw@np.sign(z[-1]),peerw.sum(1)),coverage=peerw.sum(1)/10)
   F=pd.DataFrame(dict(row=rows,date=r['dates'][j],id=ids,j=j,d=dt,k=k,asof=dt+k-1,pairA=A[-1,rows]&A[-1,b[rows]],available=available,**base,**path,**peer))
   out.append(F)
   top[k]=[list(base)]+([list(base)+list(path),list(base)+list(path)+list(peer)] if k else [])
 z=pd.concat(out,ignore_index=True);return z,top,counts
def weights(t):
 u,inv,n=np.unique(t,return_counts=True,return_inverse=True)
 return 1/n[inv]/len(u)
def ridge(X,Z,y,w):
 mu=w@X;sd=np.maximum(np.sqrt(w@((X-mu)**2)),1e-7)
 scale=lambda x:np.c_[np.ones(len(x)),np.clip((x-mu)/sd,-4,4)]
 x=scale(X);z=scale(Z);scores=[]
 for l in pen:
  b=np.zeros(x.shape[1]);p=np.r_[0,np.full(len(b)-1,l)]
  for it in range(100):
   f=expit(x@b);g=x.T@(w*(f-y))+p*b
   if np.max(abs(g))<1e-9:break
   v=np.linalg.solve((x.T*(w*f*(1-f)))@x+np.diag(p),g)
   b-=v/max(1,np.linalg.norm(v)/3)
  assert np.max(abs(g))<1e-8
  scores.append(expit(z@b))
 return np.array(scores).T
def run(m):
 r,a,q,S,b,d,ix,t,fam,A=source(m);z,groups,counts=build(m)
 audit=[];results=[];tuning=[]
 for k in K:
  g=z[z.k==k].reset_index(drop=True);day=g.d.to_numpy();js=g.j.to_numpy();i=g.id.to_numpy();sg=g.direction.to_numpy();rr=g.row.to_numpy()
  opts=groups[k]+[['move'] if k else ['own5']];B=len(opts);x=[g[col].to_numpy() for col in opts]
  assert all(np.isfinite(u).all() for u in x)
  for target in ['turn','rest']:
   grid=np.full((len(g),B*3),np.nan);current=-1
   for j in range(6,34):
    dt=q['cut'][21+j];te=np.flatnonzero(js==j);prev=np.flatnonzero(day+19<dt)
    if not len(te):continue
    # Label computation restricted to prior windows closed by d-1.
    D=day[prev];I=i[prev];start=D+(k if target=='rest' else 0)
    assert np.all(D+19<dt)
    y=q['c'][D+19,I]/q['o'][start,I]-1
    valid=(q['v'][D[:,None]+np.arange(20),I[:,None]]>0).all(1)&np.isfinite(y)
    if target=='turn':valid&=abs(y)>=.03
    tr=prev[valid];Y=(sg[tr]*y[valid]>0).astype(float);w=weights(js[tr]);n=len(set(js[tr]))
    f=(n*(w@Y)+1)/(n+2);ok=len(set(Y))==2
    grid[te]=np.column_stack([ridge(u[tr],u[te],Y,w) for u in x]) if ok else f
    va=np.isfinite(grid[tr,0]);nv=len(set(js[tr][va]));go=ok and nv>=3
    assert np.all(day[tr[va]]+19<dt)
    audit.append(dict(m=m,k=k,target=target,j=j,date=r['dates'][j],cut=dt,last_feature=dt+k-1,latest_outcome=max(day[tr]+19,default=-1),ntrain=len(tr),dates=n,inner=nv,nval=sum(va),latest_validation=max(day[tr[va]]+19,default=-1),test=len(te),active=int(go)))
    if j<12:continue
    if go:
     loss=weights(js[tr][va])@((grid[tr[va]]-Y[va,None])**2)
     def choose(idx):
      lo=min(loss[idx]);return min([h for h in idx if loss[h]<=lo+.001],key=lambda h:(h//3,-(h%3)))
     pick=choose(list(range(3*(B-1))));moment=choose(list(range(3*(B-1),3*B)))
     for h,l in enumerate(loss):tuning.append(dict(m=m,k=k,target=target,j=j,block=('mom' if h//3==B-1 else 'base path peers'.split()[h//3]),penalty=pen[h%3],brier=l,selected=(h==pick),control=(h==moment)))
    else:pick=moment=-1
    tmp=g.loc[te,['row','date','j','d','k','asof','pairA','direction','available']].copy()
    tmp['target']=target;tmp['active']=tmp.available&go;tmp['freq']=f;tmp['block']='base path peers'.split()[pick//3] if go else 'freq';tmp['penalty']=pen[pick%3] if go else 0
    tmp['pred']=np.where(tmp.active,grid[te,pick],f);tmp['simple']=np.where(tmp.active,grid[te,moment],f)
    tmp['confirm']=tmp.available&((g.move.values[te] if k else g.own5.values[te])>0)
    results.append(tmp)
 out=pd.concat(results,ignore_index=True);assert out.groupby(['target','row']).size().eq(5).all()
 assert (out['asof']==out.d+out.k-1).all()
 save(out,'private18/'+m+'_locked')
 return counts,audit,tuning
if __name__=='__main__':
 Path('private18').mkdir(exist_ok=True)
 for f in ['p18/source','p6/input','p6/locked','p6/direct']:check(f)
 accum=[[],[],[]]
 for m in areas:
  for store,rows in zip(accum,run(m)):store.extend(rows)
 for data,k in zip(accum,['origins','audit','tuning']):save(data,'p18/'+k)
 print('OK')
