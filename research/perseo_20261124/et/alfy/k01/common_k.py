from pathlib import Path
import numpy as np,pandas as pd,os,json,hashlib
from scipy.stats import rankdata,t as student
ROOT=Path(os.environ.get('ALFY_I','../i01')).resolve()
P=Path('private');R=Path('results');C=Path('cache')
KEY=['market','view','H']
I=KEY+['sid']
MARKETS=['USA','EU','TR']
def digest(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
J=Path("../j01")
def holm(p):
 x=np.asarray(p,float);i=np.argsort(np.nan_to_num(x,nan=1.));v=np.zeros_like(x)
 v[i]=np.minimum(1,np.maximum.accumulate(np.nan_to_num(x[i],nan=1)*np.arange(len(x),0,-1)))
 v[~np.isfinite(x)]=np.nan
 return v
def stats(x):
 x=np.asarray(x,float);x=x[np.isfinite(x)]
 n=len(x);m=np.mean(x) if n else np.nan
 s=dict(n=n,mean=m,t=np.nan,p=np.nan,lo=np.nan,hi=np.nan,hit=np.mean(x>1.e-10) if n else np.nan,median=np.median(x) if n else np.nan)
 if n<5:return s
 y=x-m
 se=np.sqrt(max(0,(y@y+sum(2*(1-j/4)*y[j:]@y[:-j] for j in [1,2,3]))/(n*(n-1))))
 if se<=1.e-12:return s
 ci=student.ppf(.975,n-1)*se
 return dict(s,t=m/se,p=2*student.sf(abs(m/se),n-1),lo=m-ci,hi=m+ci)
def decompose(y,r,k):
 # Center over observed cross section, then project both ranks on the same groups.
 u=rankdata(y);u-=u.mean()
 v=rankdata(r);v-=v.mean()
 d=np.linalg.norm(u)*np.linalg.norm(v)
 n=np.bincount(k)
 a=np.bincount(k,weights=u)/np.maximum(1,n);b=np.bincount(k,weights=v)/np.maximum(1,n)
 aa=a[k];bb=b[k]
 if d<1.e-12:return 0.,0.,0.
 return u@v/d,aa@bb/d,(u-aa)@(v-bb)/d
def cross(x,y):
 # x = expiring shares valued at boundary, y = new target, units of fixed ticket.
 q=np.minimum(x,y)
 return np.maximum(0,x-q),np.maximum(0,y-q)
def raw_pairs(close,high,low,good,cash):
 mid=.5*(np.log(high)+np.log(low))
 v=np.log(close[:,1:])
 s=4*(v-mid[:,1:])*(v-mid[:,:-1])
 use=(good[:,:-1]&good[:,1:]&~cash[:,:-1])&np.isfinite(s)
 return s,use
def spread(s,use):
 # newest first, at most 42 pairs available by the signal date
 assert s.shape==use.shape and s.shape[1]==42
 keep=use&(use.cumsum(axis=1)<=21);cnt=keep.sum(axis=1)
 q=np.where(keep,s,0).sum(axis=1)/21
 age=(keep*np.arange(1,43)).max(axis=1)
 return np.where(cnt==21,np.sqrt(np.maximum(0,q))*10000,np.nan),age,cnt,q

def verified():
 a=json.loads((R/'preflight.json').read_text())
 assert a['ok'] and a['engine']==digest('engine_k.py') and a['null']==digest(R/'random.csv') and a['parent']==digest(J/'SHA256.txt')
