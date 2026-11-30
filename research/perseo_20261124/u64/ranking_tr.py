"""One training example per exposure, month and broker universe; immutable paired forecast panels."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata

HERE=Path(__file__).resolve().parent
OUT=HERE/"results"
FEATURES=["momentum21","momentum63","momentum126","vol63","drawdown63","acc5_21","acc21_63"]
CUT=pd.Timestamp("2026-07-01")


def historic_point(prices,k,h):
    win=prices[k-h-2:k-h+1]
    result=np.full(prices.shape[1],np.nan)
    for a in win:
        np.copyto(result,a,where=np.isfinite(a))
    return result


def signals(prices,k):
    curr=prices[k]
    pts={h:historic_point(prices,k,h) for h in (5,21,63,126)}
    rets={h:np.log(curr/px) for h,px in pts.items()}
    w=prices[k-126:k+1]
    returns=np.diff(np.log(w),axis=0)
    filtered=np.where(np.isfinite(returns),np.abs(returns),0.)
    n=np.isfinite(w).sum(axis=0)
    eligible=(n>=114)&(filtered[-10:].max(axis=0)>0)&(filtered.max(axis=0)<=np.log(1.70))
    with np.errstate(divide="ignore",invalid="ignore"):
        # Masked moments computed without all-missing warnings.
        obs=np.isfinite(returns[-63:])
        vals=np.where(obs,returns[-63:],0.); count=obs.sum(axis=0)
        mu=vals.sum(axis=0)/np.maximum(1,count)
        vol=np.sqrt(np.where(obs,(vals-mu)**2,0.).sum(axis=0)/np.maximum(1,count-1))
        peak=np.where(np.isfinite(w[-63:]),w[-63:],-np.inf).max(axis=0)
        x=np.column_stack([rets[21],rets[63],rets[126],vol,np.log(curr/peak),
                           rets[5]-5/21*rets[21],rets[21]-rets[63]/3])
    return x,eligible&np.isfinite(x).all(axis=1)


def create_panel(work, panel=None, legacy=False):
    cat=pd.read_csv(OUT/"CATALOGO_TR.csv")
    with np.load(work/"u64_cache"/"prices.npz") as z:
        ns=z["names"];d=pd.DatetimeIndex(z["dates"]);prices=z["close"]
    if legacy:
        subset=cat.set_index("isin").loc[ns,"nel_vecchio_TR1846"].to_numpy(dtype=bool)
        ns=ns[subset];prices=prices[:,subset]
    info=cat.set_index("isin").loc[ns].copy()
    info["inception"]=pd.to_datetime(info.inception_date).fillna(pd.Timestamp.max)
    info["isin_order"]=ns;info["price_col"]=np.arange(len(ns))
    order=info.sort_values(["xetra_vetted","inception","isin_order"],ascending=[False,True,True]).price_col.to_numpy()
    keys=sorted(set(info.family));codes=pd.Categorical(info.family,categories=keys).codes
    months=d.to_period("M")
    marks=np.flatnonzero(np.r_[True,months[1:]!=months[:-1]])
    xall=[];which=[];raws=[];dates=[];stops=[];known=[]
    for i,j in zip(marks[:-1],marks[1:]):
        if i<130 or j+1>=len(d): continue
        x,ok=signals(prices,i-1)
        if ok.sum()<10:continue
        group=codes[order[ok[order]]]
        _,pos=np.unique(group,return_index=True)
        chosen=order[ok[order]][pos]
        assert len(chosen)==len(set(codes[chosen]))==len(set(ns[chosen]))
        # The representative is fixed before attaching either future price.
        g=codes[chosen]
        assert (g[:-1]<g[1:]).all()
        dest=np.full(len(keys),-1,dtype=np.int32); dest[g]=chosen
        evidence=np.full((len(keys),len(FEATURES)),np.nan,dtype=np.float32)
        evidence[g]=(rankdata(x[chosen],axis=0)-.5)/len(chosen)-.5
        obs=np.full((len(keys),2),np.nan,dtype=np.float64)
        for lag in (0,1):obs[g,lag]=np.log(prices[j+lag,chosen]/prices[i+lag,chosen])
        which.append(dest);xall.append(evidence);raws.append(obs)
        dates.append(d[i]);stops.append(d[j]);known.append(d[i-1])
    np.savez_compressed(panel or OUT/"PANNELLO_MENSILE.npz",families=np.array(keys,dtype=str),isin=ns,
                        dates=pd.DatetimeIndex(dates).to_numpy(),end=pd.DatetimeIndex(stops).to_numpy(),
                        known=pd.DatetimeIndex(known).to_numpy(),representative=np.stack(which),
                        x=np.stack(xall),y=np.stack(raws),features=np.array(FEATURES,dtype=str))


def fit_panel(panel=None, output=None):
    output=output or OUT
    output.mkdir(exist_ok=True,parents=True)
    with np.load(panel or OUT/"PANNELLO_MENSILE.npz") as z:
        d=pd.DatetimeIndex(z["dates"]); end=pd.DatetimeIndex(z["end"]); known=pd.DatetimeIndex(z["known"])
        families=z["families"]; names=z["isin"]; rep=z["representative"]; xs=z["x"].astype(float); y=z["y"]
    fit_rows=[]; picks=[]; latest=[]; sample=[]
    for i in range(len(d)):
        avail=np.flatnonzero(rep[i]>=0)
        assert np.isfinite(xs[i,avail]).all() and len(set(rep[i,avail]))==len(avail)
        sample.append(dict(date=d[i],families=len(avail),measured=int(np.isfinite(y[i,avail,0]).sum())))
    for label,p in (("LOCALE_BASE",5),("LOCALE_ACC",7)):
        gram=[]; rhs=[]
        for i in range(len(d)):
            good=(rep[i]>=0)&np.isfinite(y[i,:,0])
            design=xs[i,good,:p]
            target=(rankdata(y[i,good,0])-.5)/len(design)-.5
            # Center training month intercept on the instruments with observed labels.
            centered=design-design.mean(axis=0)
            gram.append(centered.T@centered/len(design));rhs.append(centered.T@target/len(design))
        gram=np.stack(gram);rhs=np.stack(rhs)
        for i,begin in enumerate(d):
            cutoff=min(known[i],CUT-pd.Timedelta(nanoseconds=1))
            train=np.flatnonzero(end<cutoff)
            if len(train)<24:continue
            w=np.linalg.solve(gram[train].mean(axis=0)+.02*np.eye(p),rhs[train].mean(axis=0))
            fit_rows.append(dict(date=begin,model=label,n_train=len(train),last_train_end=end[train[-1]],known=known[i],
                                 **dict(zip(FEATURES[:p],w))))
            score=xs[i,:,:p]@w
            good=np.flatnonzero(np.isfinite(score))
            sorted_idx=np.lexsort((families[good],-score[good]))
            selected=good[sorted_idx[:2]]
            assert len(set(rep[i,selected]))==2 and len(set(families[selected]))==2
            for lag in (0,1):
                returns=y[i,selected,lag]
                asset_gross=np.exp(returns)
                picks.append(dict(date=begin,end=end[i],period="STORIA" if begin<CUT else "LUG_OTT",lag=lag,
                    model=label,known=known[i],training_last=end[train[-1]],n_train=len(train),candidates=len(good),
                    A=names[rep[i,selected[0]]],B=names[rep[i,selected[1]]],
                    A_family=families[selected[0]],B_family=families[selected[1]],score_A=score[selected[0]],score_B=score[selected[1]],
                    A_return=asset_gross[0]-1,B_return=asset_gross[1]-1,ret=asset_gross.mean()-1,logret=np.log(asset_gross.mean())))
            assert train.max()<i and end[train[-1]]<known[i]<begin
        asof=pd.Timestamp("2026-11-13")
        mature=np.flatnonzero(end<asof)
        w=np.linalg.solve(gram[mature].mean(axis=0)+.02*np.eye(p),rhs[mature].mean(axis=0))
        latest.append(dict(asof=asof,model=label,months=len(mature),last_label=end[mature[-1]],
                           **dict(zip(FEATURES[:p],w))))
    fits=pd.DataFrame(fit_rows);picks=pd.DataFrame(picks)
    for label,g in fits[fits.date>=CUT].groupby("model"):
        cols=FEATURES if label=="LOCALE_ACC" else FEATURES[:5]
        assert g[cols].nunique().eq(1).all()
    pairs=picks.pivot(index=["date","end","period","lag"],columns="model",values="logret").reset_index()
    pairs["delta"]=pairs.LOCALE_ACC-pairs.LOCALE_BASE
    summary=[]
    for (period,lag),g in pairs.groupby(["period","lag"]):
        both=g.dropna(subset=["delta"])
        for variant in ("LOCALE_BASE","LOCALE_ACC"):
            r=both[variant]
            summary.append(dict(period=period,lag=lag,model=variant,dates=len(g),paired=len(r),
                                mean_log=r.mean(),cumulative=np.expm1(r.sum()) if len(r)==len(g) else np.nan,
                                delta_mean=both.delta.mean(),acc_wins=int((both.delta>1e-12).sum()),
                                acc_losses=int((both.delta< -1e-12).sum()),
                                delta_omit_best3=both.delta.sort_values().iloc[:-3].mean() if len(both)>4 else np.nan))
    for fn,frame in (("FIT",fits),("SCELTE",picks),("COPERTURA_MESI",pd.DataFrame(sample)),("ESITI_APPAIATI",pairs),("SINTESI",pd.DataFrame(summary)),("MODELLO_ULTIMO_FIT",pd.DataFrame(latest))):
        frame.to_csv(output/(fn+".csv"),index=False,float_format="%.11g")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--work",type=Path)
    a=p.parse_args()
    legacy=OUT/"TR1846_LOCALE"
    if a.work:
        create_panel(a.work)
        legacy.mkdir(parents=True,exist_ok=True)
        create_panel(a.work,legacy/"PANNELLO_MENSILE.npz",legacy=True)
    fit_panel()
    if (legacy/"PANNELLO_MENSILE.npz").exists():
        fit_panel(legacy/"PANNELLO_MENSILE.npz",legacy)
        keys=["date","end","period","lag","model"]
        events=pd.read_csv(OUT/"SCELTE.csv")[keys+["logret"]].merge(
            pd.read_csv(legacy/"SCELTE.csv")[keys+["logret"]],on=keys,validate="one_to_one",suffixes=("_esteso","_vecchio"))
        events["delta"]=events.logret_esteso-events.logret_vecchio
        events.to_csv(OUT/"CONFRONTO_UNIVERSI.csv",index=False,float_format="%.11g")
