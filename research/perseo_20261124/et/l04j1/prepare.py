"""Run in the folder containing priv2, et172, final and J1."""
import numpy as np,pandas as pd
from scipy.stats import rankdata
out={}
for m in ('TR','USA','EU'):
 d=np.load('priv2/'+m+'.npz');a=np.load('et172/'+m+'20.npy',mmap_mode='r')
 p=np.load('final/pred'+m+'20.npy',mmap_mode='r')
 meta=np.load('final/meta'+m+'.npz'); log=pd.read_csv('final/log'+m+'20.csv')
 x=d['X'];i=x[:,0].astype(int);t=x[:,-1].astype(int);y=np.load('priv2/y'+m+'.npy')
 bits=d['bits']; groups=d['groups']; cuts=log.cutoff.values
 assert (log.max_exit<cuts).all() and len(cuts)==34
 assert np.array_equal(np.sort(i),np.flatnonzero(meta['first']))
 np.testing.assert_array_equal(a[i,1],cuts[t])
 np.testing.assert_array_equal(a[i,2],x[:,1])
 np.testing.assert_array_equal(a[i,0],t+24)
 np.testing.assert_array_equal(a[i,4],x[:,3])
 np.testing.assert_array_equal(a[i,11],x[:,4])
 np.testing.assert_array_equal(p[i,9],x[:,5])
 np.testing.assert_allclose(np.expm1(a[i,8]),y,atol=1e-14)
 np.testing.assert_allclose(a[:,5:8].sum(1),a[:,8],atol=1e-13)
 fam=meta['family'];days,start,count=np.unique(a[:,1].astype(int),return_index=True,return_counts=True)
 assert np.array_equal(np.repeat(days,count),a[:,1])
 # Sufficient statistics for weighted within-day least squares. No calendar pooling.
 moments=[];features=[];nex=[]
 for day,j,n in zip(days,start,count):
  if day+19>=cuts[-1] and day not in cuts:continue
  block=a[j:j+n];s=block[:,4]
  assert (s>0).all()
  z=(2*rankdata(np.c_[s,block[:,9:12]/s[:,None]],axis=0)-n-1)/(n-1)
  if day in cuts:
   ids=i[t==np.searchsorted(cuts,day)]-j
   assert np.array_equal(np.sort(ids),np.arange(n))
   features.append(z[ids])
  if day+19>=cuts[-1]:continue
  u=np.expm1(block[:,8]);ok=np.isfinite(u)&(abs(u)>=.03)
  if not ok.any():continue
  f=fam[j:j+n][ok].astype(int);w=1/np.bincount(f)[f];w/=w.sum()
  h=np.c_[z[ok],u[ok]>0];h-=w@h
  moments.append(np.r_[day+19,ok.sum(),((h.T*w)@h).ravel()])
 stats=np.array(moments)
 assert (np.diff(stats[:,0])>0).all()
 print(m,len(x),len(stats),stats[:,1].sum(),cuts[[0,-1]],stats[-1,0])
 for k,v in dict(t=t,dates=d['dates'],fam=x[:,2].astype(int),orig=x[:,8],R=x[:,4],B=x[:,5],f=p[i,0].astype(float),old=p[i,4].astype(float),Z=np.vstack(features),stats=stats,cuts=cuts,y=y,groups=groups,bits=bits).items():out[m+k]=v
np.savez_compressed('Perseo_J1_input.npz',**out)
