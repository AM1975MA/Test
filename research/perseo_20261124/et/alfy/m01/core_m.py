from pathlib import Path
import numpy as np, pandas as pd, hashlib,json
from scipy.stats import rankdata,t as student,norm
R=Path('results');P=Path('private');K=Path('../k01');I=Path('../i01')
KEY=['market','view','H'];D=KEY+['sid'];E=D+['asset']
def digest(path):
 with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def holm(a):
 a=np.asarray(a,float);j=np.argsort(a);o=np.empty(len(a))
 o[j]=np.minimum(1,np.maximum.accumulate(np.nan_to_num(a[j],nan=1)*np.arange(len(a),0,-1)))
 o[~np.isfinite(a)]=np.nan
 return o
def stats(v):
 v=np.asarray(v,float);v=v[np.isfinite(v)];n=len(v)
 m=v.mean() if n else np.nan
 b=dict(n=n,mean=m,se=np.nan,t=np.nan,p=np.nan,lo=np.nan,hi=np.nan,hit=np.mean(v>1.e-9) if n else np.nan)
 if n<5:return b
 u=v-m
 se=np.sqrt(max(0,(u@u+sum(2*(1-j/4)*(u[j:]@u[:-j]) for j in [1,2,3]))/(n*(n-1))))
 if se<=1e-10:return b
 ci=student.ppf(.975,n-1)*se
 return dict(b,se=se,t=m/se,p=2*student.sf(abs(m/se),n-1),lo=m-ci,hi=m+ci)
def trade(old,new,os,ns,om,nm,f=1.,mult=1.):
 # Unit of deployment 1000 on a 10000 reference account. Monetary units = bps.
 # old,new are total wealth multiples before costs. om,nm are terminal price ratios.
 x=os*mult/20000.;y=ns*mult/20000.
 sold=f*1000.;invest=(sold*(1-x)-2)/(1+y)
 assert np.nanmin(invest)>0
 omv=old-x*om;nmv=new-y*nm
 hold=1000*omv-1
 changed=(1000-sold)*omv+invest*nmv-1-int(f<1)
 return changed-hold
def moments(x,y,use):
 # Moments per decision. Each available training date has equal total weight.
 a=np.concatenate([np.ones_like(x[...,:1]),x],axis=-1)
 valid=use&np.isfinite(y)
 count=valid.sum(-1,keepdims=True)
 wt=valid/np.maximum(count,1)
 a=np.where(valid[...,None],a,0.)
 return (a.swapaxes(-1,-2)@(a*wt[...,None]),(a.swapaxes(-1,-2)@(wt*np.where(valid,y,0.))[...,None])[...,0])
def fit(xx,xy,k):
 # Batched Ridge equivalent to StandardScaler + Ridge(alpha=20) using only training moments.
 A=xx[...,:k+1,:k+1];u=xy[...,:k+1]
 n=A[...,0,0]
 var=np.diagonal(A,axis1=-2,axis2=-1)/np.maximum(n[...,None],1)-(A[...,0,:]/np.maximum(n[...,None],1))**2
 var=np.where(var>1.e-12,var,1.);var[...,0]=0
 inv=np.linalg.inv(A+20*np.eye(k+1)*var[...,None,:])
 return (inv@u[...,None])[...,0],inv
def predict(z,co):
 a=np.concatenate([np.ones_like(z[...,:1]),z],axis=-1)
 return (a[...,:co.shape[-1]]@co[...,None])[...,0]
L=Path('../l01');J=Path('../j01')
def green():
 x=json.loads((R/'preflight.json').read_text())
 assert x['ok'] and all(digest(a)==b for a,b in x['sha'].items())
 assert (pd.read_csv(R/'noise.csv').holm>=.05).all()
def gate():
 a=json.loads((R/'parent.json').read_text())
 assert a['adv21']==1000000 and a['certified']==0 and not a['allow_02'] and not a['allow_03']
 return a
if __name__=='__main__':
 import sys
 green();gate()
 if '--require-02' in sys.argv or '--require-03' in sys.argv:sys.exit(2)
