"""Common cross-sectional operations. No target is an argument to the selection."""
import numpy as np,pandas as pd,os,json,hashlib
from pathlib import Path
from scipy.stats import rankdata,t as student
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
G=Path(os.environ.get("G2","/tmp/validate_g")).resolve()
H1=Path(os.environ.get("H1","/tmp/h1_delivery")).resolve()
P=Path('private').resolve()
R=Path('results').resolve()
KEY=['market','view','H']
I=KEY+['sid']
V=['RESEARCH','STRESS']
M=['USA','EU','TR']
THEMES=['blockchain','semis','gold','energy']
NEUT=['sector','vol','joint','cluster']
ALT=NEUT+['remove1','remove2','remove3']+['no_'+x for x in THEMES]+['top5','top20','top30','close']
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ready():
 s=json.loads((R/'preflight.json').read_text())
 assert s['ok'] and s['core']==sha(Path(__file__)) and s['random']==sha(R/'noise.csv')
def holm(p):
 x=np.asarray(p,dtype=float); i=np.argsort(np.nan_to_num(x,nan=1.));a=np.empty_like(x)
 a[i]=np.minimum(1,np.maximum.accumulate(np.nan_to_num(x[i],nan=1)*np.arange(len(x),0,-1)))
 a[~np.isfinite(x)]=np.nan
 return a
def stat(x):
 x=np.asarray(x,float);x=x[np.isfinite(x)]
 n=len(x);mu=x.mean() if n else np.nan
 z=dict(n=n,mean=mu,median=np.median(x) if n else np.nan,hit=(x>1e-10).mean() if n else np.nan,
        no3=np.sort(x)[:-3].mean() if n>3 else np.nan,se=np.nan,t=np.nan,p=np.nan,lo=np.nan,hi=np.nan)
 if n<5:return z
 u=x-mu
 se=np.sqrt(max(0,(u@u+sum(2*(1-j/4)*(u[j:]@u[:-j]) for j in [1,2,3]))/(n*(n-1))))
 if se<1.e-12:return z
 t=mu/se;b=student.ppf(.975,n-1)*se
 return dict(z,se=se,t=t,p=2*student.sf(abs(t),n-1),lo=mu-b,hi=mu+b)
def clusters(a):
 assert a.shape[0]==63 and np.isfinite(a).all()
 u=a-a.mean(0);u/=np.linalg.norm(u,axis=0)
 c=np.clip(1-u.T@u,0,2)
 return fcluster(linkage(squareform(c,checks=False),method='average'),.20,criterion='distance')
def center(x,b):
 if b is None:return x-x.mean()
 n=np.bincount(b)
 return x-(np.bincount(b,weights=x)/np.maximum(1,n))[b]
def residual(y,group=None,vol=None):
 a=center(y,group)
 if vol is not None:
  v=center(vol,group)
  if v@v>1.e-14:a=a-v*(v@a)/(v@v)
 return a
def scores(y,sec,vol,cl):
 a=rankdata(y);s=np.unique(sec,return_inverse=True)[1];b=rankdata(vol)
 return {'sector':residual(a,s),'vol':residual(a,None,b),'joint':residual(a,s,b),'cluster':residual(a,cl)}
def ranks(a):
 return np.argsort(np.argsort(-a,kind='stable'),kind='stable')+1
def order(y,sec,vol,cl,mom):
 # Return integer ranks, including zero for excluded names.
 o={'original':ranks(y),'momentum':ranks(mom)}
 for k,s in scores(y,sec,vol,cl).items():o[k]=ranks(np.round(s,10))
 probe=np.argsort(o['original'])[:10]
 count=np.bincount(cl[probe]);seq=sorted(np.unique(cl[probe]),key=lambda j:(-count[j],o['original'][cl==j].min()))
 def subset(mask):
  return np.where(mask,ranks(np.where(mask,y,-np.inf)),0)
 for n in [1,2,3]:o['remove'+str(n)]=subset(~np.isin(cl,seq[:n])) if len(seq)>=n else np.zeros(len(y),int)
 for key in THEMES:o['no_'+key]=subset(sec!=key)
 return o
def corr(a,b):
 u=a-a.mean();v=b-b.mean()
 d=np.sqrt((u@u)*(v@v));return u@v/d if d>1.e-14 else 0.
def rankic(y,r):return corr(rankdata(y),rankdata(r))
