"""F09. Funzioni immutate da F08, indicatori e misure della coppia."""
import warnings,sys,time
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import rankdata
assert __debug__
warnings.filterwarnings('ignore',category=RuntimeWarning,message='.*(All-NaN slice|Mean of empty slice|Degrees of freedom).*')
def rank(x):
 z=rankdata(x,nan_policy='omit')
 return np.nan_to_num((z/np.nanmean(z)-1)*np.sqrt(3))
def feature(x):
 r=np.diff(x,axis=0);ok=np.isfinite(x[-1])&(np.isfinite(r).sum(0)>=100)
 z=[x[-1]-x[-1-k] for k in (5,21,63,126)]
 z+=[np.nanstd(r[-21:],0),np.nanstd(r,0),x[-1]-np.nanmax(x[-63:],0),np.nanmean(np.minimum(r,0)**2,0)**.5,np.nanmean(r[-63:]>0,0)]
 return ok,np.column_stack(z)
def allarga(hist,old):
    assert len(hist)==127
    seen=np.isfinite(hist);count=seen.sum(0)
    dense,raw=old
    ext=(seen[-1]&(count>=21)&seen[:8].any(0))&~dense
    val=raw.copy()
    if ext.any():
        good=seen[:,ext];x=hist[:,ext];t=np.arange(127)[:,None]
        first=good.argmax(0)
        pos=np.maximum.accumulate(np.where(good,t,-1),axis=0)
        ix=np.arange(ext.sum())
        prev=np.maximum(pos,first)
        prices=x[prev,ix]
        d=np.diff(prices,axis=0)/np.sqrt(np.maximum(1,np.diff(prev,axis=0)))
        d[np.diff(prev,axis=0)==0]=np.nan
        # Rendimenti per intervalli osservati. Gli estremi di decisione sono già chiusi.
        changes=[prices[-1]-prices[-1-j] for j in (5,21,63,126)]
        z=changes+[np.nanstd(d[-21:],0),np.nanstd(d,0),prices[-1]-prices[-63:].max(0),
            np.nanmean(np.minimum(d,0)**2,0)**.5,np.nanmean(np.where(np.isfinite(d[-63:]),d[-63:]>0,np.nan),0)]
        val[ext]=np.column_stack(z)
    return dense,dense|ext,val,np.where(ext,np.sqrt(count/127.),1.)
def normal(features):
    r=rankdata(features,axis=0,nan_policy='omit')
    return np.nan_to_num((r/np.nanmean(r,axis=0)-1)*np.sqrt(3))
def on_reference(features,dense):
    # La parte densa deve coincidere bit per bit con il ranking W23.
    a=features[dense];res=np.zeros_like(features)
    res[dense]=normal(a)
    for k in range(features.shape[1]):
        ref=np.sort(a[np.isfinite(a[:,k]),k])
        z=features[:,k];ok=(~dense)&np.isfinite(z)
        if len(ref) and ok.any():
            lo=ref.searchsorted(z[ok]);hi=ref.searchsorted(z[ok],'right')
            # Midrank all'interno di un gruppo pari, interpolazione negli interstizi.
            res[ok,k]=((lo+hi+1)/(len(ref)+1)-1)*np.sqrt(3)
    return res

def state(x,idx,mask):
    b=x[:,idx];r=np.diff(b);a=np.nanstd(r[-21:]);c=np.nanstd(r)
    mov=x[-1,mask]-x[-22,mask];f=mov[np.isfinite(mov)]
    return [int(b[-1]>b[-64]) if np.isfinite(b[-1]+b[-64]) else -1,
        int(a>c) if np.isfinite(a+c) else -1,int(np.mean(f>0)>.5) if len(f) else -1]
def performance(y,s):
    ok=np.isfinite(y)
    top=np.argsort(-s,axis=0,kind='stable')[:2]
    rel=rankdata(y,nan_policy='omit');rel=(2*rel-ok.sum()-1)/(ok.sum()-1)
    yy=rel[ok];xx=rankdata(s[ok],axis=0);xx-=xx.mean(0)
    ic=(yy@xx)/(np.linalg.norm(yy)*np.linalg.norm(xx,axis=0))
    return np.stack((ic,rel[top].mean(0),100*np.expm1(y[top]).mean(0),100*np.expm1(y[top[0]]),100*np.expm1(y[top[1]])),axis=1)
