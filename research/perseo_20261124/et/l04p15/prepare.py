import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd,subprocess
from scipy.special import expit
from pathlib import Path
areas=['TR','USA','EU']
def check():
 for f in ['p14/locked','p6/input','p6/locked','p6/direct','p6/test']:
  subprocess.run(['sha256sum','--quiet','-c',f+'.sha256'],check=True)
def write(obj,name):pd.DataFrame(obj).to_csv(name+'.csv',index=False,float_format='%.12g')
def get(p):return dict(np.load(p))
def funds(m):
 r=get('priv2/'+m+'.npz');a=get('priv4/'+m+'.npz');q=get('privP/'+m+'_data.npz');x=r['X'];t=x[:,-1].astype(int);ix=x[:,1].astype(int);fam=x[:,2].astype(int)
 S=a['calls'][:,0];score=a['score'][:,0];b=a['prev'];d=a['day'];assert np.all(np.where(score>=0,1,-1)==S)
 assert np.all(q['cut'][21:][t]==d)
 z=b>=0;assert (t[b[z]]==t[z]-1).all() and (ix[b[z]]==ix[z]).all()
 A=(r['bits'][-1]&(1<<list(r['groups']).index('A2_dec')))>0
 y=np.load('priv3/y'+m+'.npy');has=abs(y)>=.03
 switch=z&(S!=S[b]);ready=z&(d[b]+19<d);prior=np.where(ready,y[b],np.nan)
 fire=switch&(abs(prior)>=.03)&(S[b]*prior>0)
 df=pd.DataFrame(dict(row=np.arange(len(t)),t=d,date=r['dates'][t],id=ix,fam=fam,prev=b,S=S,score=score,prior=prior,ready=ready,fire=fire,A=A,pairA=A&z&A[b],Y=y,end=d+19,
     false=np.where(fire&has,S*y<0,np.nan),switch=switch,ext=has))
 for j,day in enumerate(q['cut'][21:]):
  ii=np.where(t==j)[0];ids=ix[ii];pos=S[ii];f=fam[ii];_,fi,count=np.unique(f,return_counts=True,return_inverse=True)
  c=q['c'][:day,ids];v=q['v'][:day,ids]
  assert np.all(ready[ii]==(j>0 and q['cut'][20+j]+19<day)) if np.all(z[ii]) else True
  for h in [5,20]:
   ret=c[-1]/c[-h-1]-1;ok=(v[-h:]>0).all(0)&np.isfinite(ret)
   w=ok/count[fi];sd=np.bincount(fi,w);su=np.bincount(fi,w*(ret>0))
   breadth=(sum(su)-su[fi])/(sum(sd)-sd[fi])
   df.loc[ii,'own'+str(h)]=np.where(ok,ret,0);df.loc[ii,'breadth'+str(h)]=breadth
  df.loc[ii,'rotation']=np.mean(switch[ii][z[ii]]) if z[ii].any() else 0
  # Only post-event attribution
  future=q['c'][day:day+20,ids]/q['o'][day,ids]-1
  ok=(q['v'][day:day+20,ids]>0).all(0)&np.isfinite(future[-1])
  np.testing.assert_allclose(np.where(ok,future[-1],np.nan),y[ii],atol=1e-12)
  weights=ok/count[fi];W=np.bincount(fi,weights);R=np.bincount(fi,weights*np.where(ok,future[-1],0))
  df.loc[ii,'market']=(sum(R)-R[fi])/(sum(W)-W[fi])
  df.loc[ii,'peak']=(future*pos).max(0);df.loc[ii,'early']=(future*pos)[4]
 df['margin']=abs(score);df['direction']=S;df['lastsize']=abs(prior)
 for h in ['5','20']:
  df['self'+h]=S*df['own'+h];df['market'+h]=S*(df['breadth'+h]-.5)
 df['strength']=abs(score[b]);df['eval']=df.pairA
 return df,['margin','strength','direction','lastsize','self5','self20','market5','market20','rotation']
def clusters(m,h):
 raw=pd.read_csv('p14/'+m+'_locked.csv.gz');raw=raw[raw.h==h]
 z=raw[raw['index']=='all'].merge(raw[raw['index']=='ex'][['t','cluster','pS']].rename(columns={'pS':'outside'}),on=['t','cluster'],validate='one_to_one')
 z['fire']=z.pS<.5;z['false']=np.where(z.fire&(z.Y!=0)&z.Y.notna(),z.Y>0,np.nan);z['eval']=True;z['end']=z.t+h
 z['diffusion']=z.groupby('t').fire.transform('mean')
 z['mktweak']=z.ponlyM<.5;z['relweak']=z.ponlyR<.5
 z['direct']=z.pD<.5;z['exdown']=z.outside<.5
 assert np.allclose(z.fM+z.fR,z.fS)
 return z,['pS','pD','ponlyM','ponlyR','outside','diffusion']
def train(z,features,m,key):
 # Labels never passed to a fit until the prior outcome is closed.
 Q=z[features].to_numpy();t=z.t.to_numpy();end=z.end.to_numpy();y=z.false.to_numpy()
 months=z.date.str[:7].to_numpy();fire=z.fire.to_numpy();lambdas=np.array([.01,.1,1.]);audit=[]
 pred=np.full((len(z),3),np.nan);sel=np.full(len(z),np.nan);ref=sel.copy()
 def wt(rows):
  _,i,n=np.unique(t[rows],return_counts=True,return_inverse=True)
  return 1/n[i]/len(n)
 for mo in sorted(set(months)):
  if mo<'2024-07':continue
  cut=t[months==mo].min();tr=np.where((end<cut)&np.isfinite(y))[0];te=np.where((months==mo)&fire)[0]
  assert np.all(end[tr]<cut)
  if not len(te):continue
  assert np.isfinite(Q[np.r_[tr,te]]).all()
  w=wt(tr);n=len(set(t[tr]));f=(w@y[tr]*n+1)/(n+2);ref[te]=f;pred[te]=f
  ok=len(set(y[tr]))==2
  if ok:
   x=Q[tr];mu=w@x;sd=np.maximum(np.sqrt(w@(x-mu)**2),1e-7)
   design=lambda i:np.c_[np.ones(len(i)),np.clip((Q[i]-mu)/sd,-4,4)]
   X=design(tr);B=design(te)
   for k,r in enumerate(lambdas):
    beta=np.zeros(X.shape[1]);pen=np.r_[0,np.full(X.shape[1]-1,r)]
    for _ in range(60):
     p=expit(X@beta);g=X.T@(w*(p-y[tr]))+pen*beta
     if np.max(abs(g))<1e-10:break
     beta-=np.linalg.solve((X.T*(w*p*(1-p)))@X+np.diag(pen),g)
    assert np.max(abs(g))<1e-8
    pred[te,k]=expit(B@beta)
  if mo<'2025-01':continue
  va=tr[np.isfinite(pred[tr,0])];nv=len(set(t[va]));go=ok and nv>=3;pick=-1
  if go:
   pick=np.argmin(wt(va)@((pred[va]-y[va,None])**2));sel[te]=pred[te,pick]
  else:sel[te]=f
  audit.append(dict(area=m,study=key,month=mo,cut=cut,latest=max(end[tr],default=-1),ntrain=len(tr),dates=n,inner=nv,latest_inner=max(end[va],default=-1),penalty=lambdas[pick] if go else 0,n=len(te)))
  z.loc[te,'active']=int(go)
 z['pred']=sel;z['ref']=ref;z['veto']=(sel>=.8)&(z.active==1)
 assert np.all(np.isfinite(sel[fire&(months>='2025-01')]))
 assert not np.any(z.veto&~z.fire)
 return z,audit
if __name__=='__main__':
 check();Path('private').mkdir(exist_ok=True);aud=[]
 for m in areas:
  for key in ['S','H20','H5']:
   z,F=funds(m) if key=='S' else clusters(m,int(key[1:]))
   z,au=train(z,F,m,key);aud.extend(au)
   z.to_pickle('private/'+m+key+'.pkl')
   write(z.loc[z.fire,['date','t',('id' if key=='S' else 'cluster')]+F+['eval','pred','ref','veto']],'private/'+m+key+'_calls')
 write(aud,'p15/timing')
