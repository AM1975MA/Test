import sys
import ctypes as ct
from pathlib import Path
import numpy as np,pandas as pd
sys.path.insert(0,"et182")
import broker
dst=Path("et192/revisione")
def localbroker():
 fn=ct.CDLL(str(dst/'d2.so')).run_d2
 p,i,s=ct.c_void_p,ct.c_int,ct.c_int64
 fn.argtypes=[ct.POINTER(broker._Market),p,p,p,s,s,i,i,p,i,i,i,p,p,ct.POINTER(broker._Fill)]
 fn.restype=i
 return fn
broker._load=localbroker
import model
markets=['USA','EU','TR'];runs=['base','cost','lag','joint']
def d192(t):
 z=t.z;first=z.months[24];q=z.q
 ids,w14=model.run(t,'E0000',output=True)
 alt,w13=model.run(t,'E0013',output=True)
 np.testing.assert_array_equal(ids,alt)
 u=model.NS(**vars(t));u.info=t.info.copy()
 w=u.info[:,1];typeidx=t.info[:,2].astype(int)
 bonus=(1-w)*np.choose(typeidx,[0,0,.25,.75]);bonus[(w<=.500001)|(~z.test)]=0
 coeff=np.ones(z.n);audit=[]
 for ix in np.flatnonzero(z.ix>=first):
  k=z.ix[ix];a,b=t.ids[ix];h=np.array([a,b])
  prices=np.where(q['low_observed'][k-64:k,h],q['C'][k-64:k,h],np.nan)
  change=np.diff(np.log(prices),axis=0)
  ok=np.isfinite(change).all(1);cnt=int(ok.sum())
  if cnt>=42:
   f1,f2=change[ok].std(axis=0,ddof=1)
   lam=min(1.,f2/f1) if f1>0 else 0.
  else:lam=0.
  coeff[k:z.end[ix]]=lam
  audit.append([cnt,lam,bonus[ix],bonus[ix]*(1-lam)])
 # Equivalenza prima di TRAIL con applicazione giornaliera dopo TRAIL.
 w+=bonus*coeff[z.ix]
 newids,pre=model.run(u,'E0000',output=True)
 coeff[-1]=coeff[-2]
 post=w14+(w13-w14)*coeff[:,None]
 np.testing.assert_array_equal(ids,newids)
 error=np.max(abs(pre-post));assert error<1.e-13,error
 assert post.min()>=-1.e-13 and np.max(post.sum(axis=1))<=1+1.e-13
 return ids,pre,post,np.array(audit),error
def market(m):
 src=np.load('tmp190/conti_'+m+'.npz');rs=src['r'];orig=src['nav'];z=model.market(m);q=z.q
 old=np.load('tmp185/segnali_valid.npz');assert np.array_equal(old['r'],rs)
 area=np.load('tmp185/coppie_valid.npz')['x'][0,:,11]==markets.index(m)
 wd=old['w'][:,7][:,area];assert wd.shape==(91,z.test.sum())
 t=z.months[24];n=z.n
 caps=q['g'].copy();caps[:t]=1.
 # Prevent early shocks before entering the first 2024 trade using signal h-1.
 book=z.book;ud,uneg=book._buffers[3:5];saved=ud.copy(),uneg.copy()
 tables=[];audits=[];paths=np.zeros((91,2,4,n));maxerr=0.
 for j,r in enumerate(rs):
  t0=model.path(m,r,'D')
  ids,pre,post,audit,error=d192(t0);maxerr=max(maxerr,error);audits.append(audit)
  for s,sc in enumerate(runs):
   result=book.run(ids,pre,q['dist'],q['g'],sc,True,True)
   paths[j,1,s]=result['nav']
   after=book.run(ids,post,q['dist'],q['g'],sc,True,True)
   assert np.max(abs(paths[j,1,s]-after['nav']))<1.e-7
   np.testing.assert_array_equal(result['nav'][:t+1],orig[j,3,s,:t+1])
   tables.append([m,r,'D',sc,result['orders'][t:].sum(),result['fees'][t:].sum(),result['stops'][t:].sum()])
  t1=model.path(m,r,'NO_CLUSTER');t1.info[z.test,1]=wd[j]
  sel,targets=model.run(t1,'E0000',cap=False,shock=False,output=True)
  ud[:t-1]=0.;uneg[:t-1]=0.
  for s,sc in enumerate(runs):
   res0=book.run(sel,targets,q['dist'],z.nocap,sc,True,False)
   np.testing.assert_array_equal(res0['nav'],orig[j,4,s])
   result=book.run(sel,targets,q['dist'],caps,sc,True,True)
   np.testing.assert_array_equal(result['nav'][:t+1],orig[j,4,s,:t+1])
   paths[j,0,s]=result['nav']
   tables.append([m,r,'C',sc,result['orders'][t:].sum(),result['fees'][t:].sum(),result['stops'][t:].sum()])
  ud[:]=saved[0];uneg[:]=saved[1]
 a=np.array(audits)
 print(m,'activations',a.shape,'nobs',a[...,0].min(),'lambda range',a[...,1].min(),a[...,1].max(),'parent bonus >0',np.sum(a[:-1,:,2]>0),'changes',np.sum(a[:-1,:,3]>1.e-12),'catalogo',np.sum(a[-1,:,3]>1.e-12),'err',maxerr,flush=True)
 np.savez_compressed(dst/f'CD_{m}.npz',nav=paths,audit=a)
 return tables
if __name__=='__main__':
 allrows=[]
 for m in ['TR','USA','EU']:
  allrows+=market(m);model.market.cache_clear();model.choices.cache_clear()
 pd.DataFrame(allrows,columns='area r k scenario orders fees stops'.split()).to_csv(dst/'eseguiti.csv',index=False)

