"""Data reader and signal builders from ET06. Truncated before legacy runner."""
import os,sys,types
from pathlib import Path
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
for k in ('MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
sys.dont_write_bytecode=True
E=Path(__file__).resolve().parents[1];R=E/'results';D=E/'dati'
sys.path.insert(0,str(E/'code'/'motore'))
import numpy as np,pandas as pd
import stop_rules,reentry,flussi
engine=stop_rules.extended_engine(reentry)
BEGIN=pd.Timestamp('2022-01-03');CUT=pd.Timestamp('2024-06-14');END=pd.Timestamp('2026-11-02')
MARKETS=['USA','EU','TR']
ARMS=['UNICA','Adattivo','Allarga','Stringi','Direzione','Volatilita','Fisso4','Fisso8','Senza']
CASES={'base':(15,0,0),'cost':(30,0,0),'lag':(15,1,0),'joint':(30,1,10)}
def save(f,name):f.to_csv(R/name,index=False,compression={'method':'gzip','mtime':0} if name.endswith('.gz') else None)
def read(f):return pd.read_csv(f,float_precision='round_trip',parse_dates=['date'])
def slope(a):
    t=np.arange(a.shape[-1],dtype=float);t-=t.mean()
    return np.sum(a*t,axis=-1)/(t@t)
def signals(cl,days):
    assert cl.index[-len(days):].equals(days)
    lc=np.log(cl.where(cl>0))
    vol=lc.diff().rolling(63,min_periods=50).std(ddof=1).shift().reindex(days).to_numpy()
    a=lc.to_numpy()[-len(days)-21:-1]
    z=np.lib.stride_tricks.sliding_window_view(a,21,axis=0)
    b=slope(z);t=np.arange(-10.,11.)**2;t-=t.mean()
    acc=2*np.sum(z*t,axis=-1)/(t@t)
    short=slope(np.lib.stride_tricks.sliding_window_view(a,5,axis=0))
    rolling=np.lib.stride_tricks.sliding_window_view(short,17,axis=0)
    up=(rolling>0).sum(axis=-1);dn=(rolling<0).sum(axis=-1)
    valid=np.isfinite(b+acc+vol)
    strong=valid&(b>0)&((acc>0)|(up>=12));weak=valid&(b<0)&((acc<0)|(dn>=12))
    state=strong.astype(int)-weak.astype(int)
    flat=np.full_like(b,.055)
    wide=np.where(strong,np.clip(vol*3,.065,.08),.055)
    narrow=np.where(weak,np.clip(vol*3,.04,.055),.055)
    raw={'UNICA':flat,'Adattivo':np.where(strong,wide,narrow),'Allarga':wide,'Stringi':narrow,
         'Direzione':np.select([strong,weak],[.065,.04],.055),'Volatilita':np.where(np.isfinite(vol),np.clip(vol*3,.055,.12),.055),
         'Fisso4':np.full_like(b,.04),'Fisso8':np.full_like(b,.08),'Senza':flat}
    thresholds={k:np.column_stack([v,np.full((len(days),2),.055)]) for k,v in raw.items()}
    for k,i in zip(np.linspace(0,len(days)-1,45,dtype=int),np.linspace(0,b.shape[1]-1,45,dtype=int)):
        if not valid[k,i]:continue
        y=lc.loc[lc.index<days[k]].iloc[-21:,i].to_numpy();assert np.isfinite(y).all()
        fit=np.polyfit(np.arange(-10,11),y,2)
        np.testing.assert_allclose([b[k,i],acc[k,i]],[fit[1],2*fit[0]],atol=2e-13,rtol=0)
        np.testing.assert_allclose(y,z[k,i])
    return thresholds,dict(slope=b,acc=acc,positive=up,negative=dn,sigma=vol,valid=valid,state=state)
@lru_cache(maxsize=6)
def context(m,short=False):
    with np.load(D/(m+'.npz'),allow_pickle=False) as src:
        q={k:src[k] for k in src.files}
    days=pd.DatetimeIndex(q['dates']);tape=q.pop('unica');bm=q.pop('bm').item()
    cl=pd.DataFrame(q.pop('close'),index=pd.DatetimeIndex(q.pop('calendar')),columns=q['tickers'][:-2])
    if short:
        n=days.searchsorted(CUT,side='right')
        for k in q:
            if k in ['d1','d2','weights','alt']:q[k]=q[k][:,:n]
            elif k!='tickers':q[k]=q[k][:n]
        days=days[:n];tape=tape[:n];cl=cl.loc[:CUT]
    assert days[-1]==(CUT if short else END)
    th,feat=signals(cl,days)
    return types.SimpleNamespace(q=q,tape=tape,days=days,bm=bm,th=th,feat=feat,m=m)
