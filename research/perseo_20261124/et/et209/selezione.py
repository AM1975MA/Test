from pathlib import Path
import numpy as np,pandas as pd, sys, warnings,hashlib
sys.path.insert(0,'W03')
from ranking import feature,rank,percentile
from multiprocessing import get_context
P=Path('et209')
a=np.load('inputs/Perseo_F29/frozen/corrette/TR.npz')
d=pd.DatetimeIndex(a['dates']);end=d.get_loc('2026-11-02')
x=np.log(a['close'][:end+1]);names=a['names']
assert d.is_unique and d.is_monotonic_increasing
hs=np.flatnonzero(~d.to_period('M').duplicated())+1
hs=hs[(hs>=d.get_loc('2020-01-02'))&(hs<end)]
assert len(hs)==82
ids=np.r_[0,71:101,171:201,271:301]
mask=np.vstack([np.ones(len(names),bool),np.load('et182/disegno/mask_TR.npy')])[ids]
models=['R','L','H','M','N','T','C','D','J','NC','F','JL']
lam=[.1,.01,1.]
cuts=[None,.60,.80,.95]
def date(i):return str(d[i].date())
def rose(X,ok,B,mom,beta,masks):
 s=np.column_stack([B@beta,np.where(np.isfinite(mom),mom,-np.inf)])
 order=np.argsort(-np.where(ok[:,None],s,-np.inf),axis=0,kind='stable').T
 top=np.array([[z[m[z]][:10] for m in masks] for z in order])
 assert ok[top].all() and np.isfinite(s[top,np.arange(4)[:,None,None]]).all()
 r=np.diff(X[-64:],axis=0)[:,top]
 u=r[:,:,:,:1];v=r[:,:,:,1:];good=np.isfinite(u)&np.isfinite(v)
 count=good.sum(0);u=np.where(good,u,0.);v=np.where(good,v,0.)
 uc=u-u.sum(0)/count;vc=v-v.sum(0)/count
 rho=(good*uc*vc).sum(0)/np.sqrt((good*uc*uc).sum(0)*(good*vc*vc).sum(0))
 rho[count<45]=np.nan
 choices=np.stack([np.zeros(count.shape[:2],int)]+[(rho<t).argmax(2) for t in cuts[1:]],1)+1
 return s,top,choices,rho
def rolling(X,hh,record=False):
 cache=[];queue=[];val=[];logs=[];piani=[];inner=[];param=[];ext=[];fits=[];stats=[];skips=[]
 for i,h in enumerate(hh):
  assert h<=len(X)
  while queue and queue[0][0]+26<=h:
   j,ok,B,old=queue.pop(0)
   assert j+21<=h-5
   y=X[j+21]-X[j];good=ok&np.isfinite(y)
   if good.sum()<=10:skips.append(date(j));continue
   b=B[good];b=b-b.mean(0);z=rank(y[good])
   cache.append((j,b.T@b/len(z),b.T@z/len(z)))
   if old is not None:
    scores,pp,limit=old
    ic=np.array([np.corrcoef(rank(v[good]),z)[0,1] for v in scores.T])
    pct=np.full(len(y),.5);pct[good]=percentile(y[good])
    val.append((j,limit,ic,pct[pp].mean(-1),good[pp].sum(-1)))
  w=X[h-127:h];ok,B,mom=feature(w);old=None
  if len(cache)>=12:
   G,U=[np.mean([f[k] for f in cache],0) for k in (1,2)]
   beta=np.stack([np.linalg.solve(G+t*np.eye(9),U) for t in lam],1)
   scores,top,ch,rho=rose(w,ok,B,mom,beta,mask if i>=27 else mask[:1])
   pp=np.array([[[top[t,0,0],top[t,0,k]] for k in ch[t,:,0]] for t in range(3)])
   limit=cache[-1][0]+21;assert limit<=h-5
   old=scores,pp,limit
   fits.append([date(h),date(h-1),len(cache),date(limit),h-limit,len(val),*beta.T.ravel()])
   if i>=27:
    assert len(val)>=12
    ic,pc=[np.mean([q[k] for q in val],0) for k in [2,3]]
    assert np.isfinite(ic).all() and np.isfinite(pc).all()
    N=ic[:3].argmax();T=pc[:,0].argmax();D=pc[0].argmax();A,J=np.unravel_index(pc.argmax(),pc.shape)
    spec=[(0,0),(1,0),(2,0),(3,0),(N,0),(T,0),(0,2),(0,D),(A,J),(N,2),(0,0),(A,0)]
    cur=[];mm=np.arange(len(mask))
    for label,(t,c) in zip(models,spec):
     b=ch[t,c];pair=top[t,mm[:,None],np.stack([b*0,b],1)]
     assert mask[mm[:,None],pair].all()
     cur.append(pair)
     if record:
      for r,g,k,rr in zip(ids,pair,b,rho[t,mm,b-1]):
       piani.append([date(h),r,label,lam[t] if t<3 else None,cuts[c],*g,k+1,rr])
    cur=np.stack(cur);ext.append(cur)
    if record:
     for j,e,*_ in val:
      assert e<=j-5 and j+21<=h-5
      inner.append([date(h),date(j),date(e),date(j+21),j-e,h-j-21])
     for t in range(3):
      for c in range(4):param.append([date(h),lam[t],cuts[c],ic[t],pc[t,c],len(val)])
     stats.append((h,ok,scores,top,spec))
    logs.append((date(h),hashlib.sha256(beta.tobytes()+ic.tobytes()+pc.tobytes()+cur.tobytes()+ch.tobytes()+top.tobytes()+rho.tobytes()+np.asarray(spec).tobytes()).hexdigest()))
  queue.append((h,ok,B,old))
 if record:
  def save(v,cols,file):pd.DataFrame(v,columns=cols.split()).to_csv(P/file,index=False)
  save(fits,'piano noto gruppi fine_fit gap validi '+' '.join(f'b{i}_{j}' for i in lam for j in range(9)),'fit.csv')
  save(inner,'esterna interna fine_fit fine_validazione gap_fit gap_val','interni.csv')
  save(param,'piano lambda soglia ic percentile mesi','parametri.csv')
  save(piani,'piano paniere modello lambda soglia a b rango_b rho','piani.csv.gz')
  np.savez_compressed(P/'scelte.npz',pairs=ext,ids=ids,models=models,hs=hh[27:])
  print('scelte',np.shape(ext),'fit',len(fits),'interni',len(inner),skips,flush=True)
  return logs,stats,np.array(ext)
 return logs[-1]
def audit(job):
 i,alter=job;h=hs[i]
 if alter:
  z=x.copy();z[h:]=np.random.default_rng(h).normal(1,3,z[h:].shape)
 else:z=x[:h]
 return (*rolling(z,hs[:i+1]),alter)
def checks(stats,pairs):
 prev=pd.read_csv('W03/selezioni_TR.csv')
 for label in ['R','N','T','C']:
  t=prev[prev.metodo==label] if label!='C' else pd.read_csv('W03/coppie_TR.csv').query("metodo=='RC'")
  assert np.array_equal(t[['a','b']].values,pairs[:,models.index(label),0,:]),label
 data=[];general=[]
 for l,(h,ok,s,top,spec) in enumerate(stats):
  if h+21>end:continue
  y=x[h+21]-x[h];good=ok&np.isfinite(y)
  if good.sum()<=10:continue
  z=np.full(len(y),np.nan);z[good]=percentile(y[good])
  for idx,(label,(t,c)) in enumerate(zip(models,spec)):
   q=pairs[l,idx];p=z[q];r=y[q];ten=z[top[t]]
   if label=='F':p[:,1]=p[:,0];r[:,1]=r[:,0]
   a=good&np.isfinite(s[:,t])
   ic=np.corrcoef(rank(s[a,t]),rank(y[a]))[0,1]
   general.append([date(h),label,ic,a.sum()])
   for m,ident in enumerate(ids):
    data.append([date(h),ident,label,ic,np.nanmean(ten[m]),np.nanmean(p[m]),np.mean(np.nan_to_num(p[m],nan=.5)),*p[m],*np.expm1(r[m]),np.isfinite(p[m]).sum()])
 pd.DataFrame(data,columns='piano paniere modello ic top10 top2 top2_neutro pct1 pct2 rend1 rend2 noti'.split()).to_csv(P/'qualita.csv.gz',index=False)
 print('replica 220/220, gruppi esito',len(general)//len(models),flush=True)
if __name__=='__main__':
 logs,stats,pairs=rolling(x[:hs[-1]],hs,True)
 checks(stats,pairs)
 jobs=[(i,0) for i in range(27,82)]+[(i,1) for i in range(27,82,6)]
 with get_context('fork').Pool(5) as pool:out=pool.map(audit,jobs)
 assert all(dict(logs)[h]==v for h,v,_ in out)
 pd.DataFrame(out,columns=['piano','impronta','alterato']).to_csv(P/'audit.csv',index=False)
 print('audit',len(out),'ok')
