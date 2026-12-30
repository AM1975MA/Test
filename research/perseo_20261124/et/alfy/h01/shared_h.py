from pathlib import Path
import numpy as np,pandas as pd,hashlib
from scipy.stats import t as student
import os,json
R,P=Path("results"),Path("private")
G=Path(os.environ.get("G2","/tmp/validate_g"))
D=Path(os.environ.get("D1","../d01"))
MARKETS=['TR','USA','EU']
LEVELS=[500000,1000000]
SIZES=[250,500,1000,2000,5000,10000]
KEY=['market','view','H']
COLS=KEY+['adv']
I=['view','H','sid']
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def stats(v):
    x=np.asarray(v,dtype=float);x=x[np.isfinite(x)]
    n=len(x)
    if n==0:return dict(n=0)
    mu=x.mean()
    s=dict(n=n,bp=mu,median_bp=np.median(x),positive=np.mean(x>1e-10),trim3=np.sort(x)[:-3].mean() if n>3 else np.nan)
    if n<5:return s
    z=x-mu
    var=z@z+sum(2*(1-j/4)*(z[j:]@z[:-j]) for j in [1,2,3])
    se=np.sqrt(max(0,var)/(n*(n-1)))
    t=mu/se if se>1e-14 else np.nan
    w=student.ppf(.975,n-1)*se
    return dict(**s,se=se,t=t,p=2*student.sf(abs(t),n-1),lo95=mu-w,hi95=mu+w)
def holm(v):
    a=np.asarray(v,dtype=float)
    ix=np.argsort(np.where(np.isfinite(a),a,1.))
    out=np.ones(len(a))
    out[ix]=np.minimum(1,np.maximum.accumulate(np.nan_to_num(a[ix],nan=1)*np.arange(len(a),0,-1)))
    out[~np.isfinite(a)]=np.nan
    return out
def select(z):
    # G2 uses first for ties in the frozen, per-date asset order.
    z=z.copy()
    for col,name in [('mix_resid','model'),('mom63','mom')]:
        z[name]=z.groupby(I,sort=False)[col].rank(ascending=False,method='first')<=10
    z['liquid']=z.adv21>=1000000
    z['restricted']=z.mix_resid.where(z.liquid).groupby([z[k] for k in I],sort=False).rank(ascending=False,method='first')<=10
    return z
def friction(spread,vol,adv,size,fee=1,impact=0):
    return spread + 2e4*fee/size + 2e4*impact*vol*np.sqrt(size/adv)
def control():
    q=json.loads((R/'preflight.json').read_text())
    assert q['pass'] and q['G2']==sha(G/'results/gate01G.json') and q['source']==sha('shared_h.py')
    return q
