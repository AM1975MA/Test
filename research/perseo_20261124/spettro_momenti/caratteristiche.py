"""Finestra causale di 126/128 sedute, momenti corretti e spettri unilaterali di Welch."""
import warnings
import sys
import numpy as np
import pandas as pd
from scipy import stats, signal
from common import OUT, PREV, WORK, KEY, VARS, MARKETS, CUT, market, state, load_csv, save

def fractions(x):
    hann = signal.windows.hann(64, sym=False)[:, None]
    sums = np.zeros((33, x.shape[1]))
    count = np.zeros(x.shape[1],dtype=int)
    for start in (0,32,64):
        v=x[start:start+64]
        valid=np.isfinite(v)
        n=valid.sum(axis=0)
        mean=np.nansum(v,axis=0)/np.maximum(n,1)
        windowed=np.where(valid,v-mean,0)*hann
        energy=(hann**2*valid).sum(axis=0)
        ps=np.abs(np.fft.rfft(windowed,axis=0))**2/np.maximum(energy,1e-300)
        ps[1:-1]*=2
        ok=n>=58
        sums[:,ok]+=ps[:,ok]
        count+=ok
    total=sums[1:].sum(axis=0)
    return np.divide(sums[2:9].sum(axis=0),total,out=np.full(x.shape[1],np.nan),
                     where=(count>=2)&(total>0))

def compute(x):
    assert x.shape[0]==128
    m=x[-126:]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",RuntimeWarning)
        eligible=(np.isfinite(m).sum(axis=0)>=100)&(np.nanvar(m,axis=0)>0)
        k=stats.kurtosis(m,axis=0,bias=False,nan_policy="omit")
        s=stats.skew(m,axis=0,bias=False,nan_policy="omit")
        trimmed=m.copy()
        extreme=np.abs(m-np.nanmean(m,axis=0))
        trimmed[np.argmax(np.nan_to_num(extreme,nan=-1),axis=0),np.arange(m.shape[1])]=np.nan
        kt=stats.kurtosis(trimmed,axis=0,bias=False,nan_policy="omit")
    for v in (k,s,kt): v[~eligible]=np.nan
    last=x[-21:]
    den=np.sqrt(np.nansum(last**2,axis=0))
    tilt=np.divide(np.nansum(last,axis=0),den,out=np.full(len(den),np.nan),
                   where=(np.isfinite(last).sum(axis=0)>=17)&(den>0))
    band=fractions(x)
    return np.column_stack((k,s,band,fractions(np.abs(x)),band*np.tanh(tilt),kt))

def synthetic():
    t=np.arange(128)
    x=np.column_stack([np.sin(2*np.pi*t/16),np.sin(2*np.pi*t/4)])
    np.testing.assert_allclose(fractions(x),[1,0],atol=1e-12)
    rng=np.random.default_rng(20261206)
    z=rng.standard_normal((128,4))
    z[28:31,1]=np.nan
    a,b=compute(z),compute(-z)
    np.testing.assert_allclose(a,b*np.array([1,-1,1,1,-1,1]),atol=1e-12)
    ref=signal.welch(z[:,0],window="hann",nperseg=64,noverlap=32,detrend="constant")[1]
    np.testing.assert_allclose(fractions(z)[0],ref[2:9].sum()/ref[1:].sum(),atol=1e-12)
    z[:100,0]=np.nan
    assert np.isnan(compute(z)[0]).all()
    z[:,0]=0
    assert np.isnan(compute(z)[0]).all()

def prepare(name,span):
    source=load_csv(PREV/f"distribuzione_{name}_{span}.csv.gz")
    with np.load(WORK/"corrette"/f"{name}.npz") as f:
        dates=pd.DatetimeIndex(f["dates"])
        n=dates.searchsorted(state(name,span).days[-1],side="right")
        dates=dates[:n]; ids=pd.Index(f["names"]); prices=f["close"][:n]
    lr=np.diff(np.log(prices),axis=0,prepend=np.full((1,len(ids)),np.nan))
    out=[]
    for date,g in source.groupby("date"):
        j=dates.get_loc(date); col=ids.get_indexer(g.ticker)
        assert j>=128 and min(col)>=0
        rel=lr[j-128:j,col]-lr[j-128:j,ids.get_loc(market.BM[name]),None]
        raw=pd.DataFrame(compute(rel),columns=VARS+["kurt_trim"],index=g.index)
        ranks=raw.rank(pct=True,method="average")-.5
        row=g[KEY].copy()
        row["known"]=dates[j-1]
        for c in raw:
            row[c]=ranks[c].fillna(0)
            row[c+"_raw"]=raw[c]
        out.append(row)
    result=pd.concat(out,ignore_index=True)
    save(result,OUT/f"variabili_{name}_{span}.csv.gz")
    return result

if __name__=="__main__":
    synthetic()
    for name in sys.argv[1:] or MARKETS:
        big=prepare(name,"full")
        small=prepare(name,"prefix")
        pd.testing.assert_frame_equal(small,big[big.date<=CUT].reset_index(drop=True))
        print(name,len(big),len(small),"feature prefix OK",flush=True)
