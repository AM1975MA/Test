"""Verify dated decisions with mutated future quotes and independent slope calculations."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from run61 import prices, scores, peer_median, estimate, ordered


def direct_pair(op, pos, begin, end):
    if len(pos)!=2:
        return np.nan
    return np.log(np.mean(op[end,pos]/op[begin,pos]))


def check(market,out,inputs,cache):
    d,n,op,cl=prices(market,inputs,cache)
    n=np.asarray(n,dtype=str)
    ix=pd.Index(n)
    m=pd.read_csv(out/"MESI.csv",parse_dates=["date","cutoff","entry","exit"]).query("market==@market")
    chosen=pd.read_csv(out/"SCELTE.csv.gz",parse_dates=["date"]).query("market==@market")
    rng=np.random.default_rng(611)
    trials,scalars=0,0
    for date,g in m.groupby("date"):
        k=d.get_loc(date)
        names=chosen[chosen.date.eq(date)]
        f=next(r for r in g.itertuples() if r.lag==0)
        # Mutate the decision day and all four following bars. Remove the rest of the future.
        perm=rng.permutation(len(n))
        truncated=np.array(cl[k-190:k+5,perm],copy=True)
        truncated[190:]*=7.
        window=np.diff(np.log(truncated),axis=0)[:189]
        fac=peer_median(window)
        res,raw,beta,spec,floor=estimate(window,fac,np.isfinite(truncated[189]))
        with np.load(out/f"SCORE_{market}_{date.year}.npz") as z:
            zpos=pd.DatetimeIndex(z["dates"]).get_loc(date)
            np.testing.assert_array_equal(z["names"],n)
            np.testing.assert_allclose(res,z["residual"][zpos,perm],atol=1e-10,rtol=1e-10)
            np.testing.assert_allclose(raw,z["total"][zpos,perm],atol=1e-10,rtol=1e-10)
        ranked=ordered(res,n[perm],2)
        np.testing.assert_array_equal(n[perm][ranked],names[names.method.eq("U61")].sort_values("role").ticker)
        for j in ranked:
            # Independent daily leave-one-out median and OLS on the two selected ETFs.
            others=np.delete(window,j,axis=1)
            enough = np.isfinite(others).sum(axis=1)>=10
            reference = np.full(len(others),np.nan)
            reference[enough] = np.nanmedian(others[enough],axis=1)
            fits=np.isfinite(reference[:126]) & np.isfinite(window[:126,j])
            recent=np.isfinite(reference[126:]) & np.isfinite(window[126:,j])
            x=reference[:126][fits]; y=window[:126,j][fits]
            slope,intercept=np.polyfit(x,y,1)
            sigma=np.std(y-intercept-slope*x,ddof=1)
            zscore=np.mean(window[126:,j][recent]-slope*reference[126:][recent])*np.sqrt(63)/max(sigma,floor)
            np.testing.assert_allclose([slope,sigma,zscore],[beta[j],spec[j],res[j]],atol=1e-8)
            scalars+=1
        for r in g.itertuples():
            for method, sel in names.groupby("method"):
                ticks=ix.get_indexer(sel.sort_values("role").ticker)
                result=direct_pair(op,ticks,d.get_loc(r.entry),d.get_loc(r.exit))
                np.testing.assert_allclose(result,getattr(r,method+"_PAIR"),atol=3e-14,equal_nan=True)
        assert f.cutoff==d[k-1] and f.cutoff<date
        trials+=1
    source=pd.read_csv(out/"SHOCK_DERIVATI.csv",parse_dates=["date"]).set_index("date")
    ev=pd.read_csv(out/"EVENTI.csv",parse_dates=["date","last_fit_end","entry","exit","known"]).query("market==@market")
    picks=pd.read_csv(out/"SCELTE_EVENTI.csv",parse_dates=["date"]).query("market==@market")
    groups={t:g for t,g in scores(market,inputs).groupby("signal_date")}
    history=[];ne=0;nb=0
    for e in ev.itertuples():
        k=d.get_loc(e.entry)
        assert d[k-1]<=e.date<d[k] and source.loc[e.date,"shock_bp"]==e.shock_bp
        if e.usable:
            assert e.last_fit_end<e.date and e.known<e.date
            f=groups[e.known].set_index("ticker").score.reindex(n).dropna().sort_values(ascending=False).head(10)
            predictions={}
            for name in f.index:
                j=ix.get_loc(name)
                fit=np.array([(s,rr[j]) for finish,s,rr in history[-24:] if np.isfinite(rr[j])])
                if len(fit)>=12 and fit[:,0].var()>0:
                    predictions[name]=float(np.polyfit(fit[:,0],fit[:,1],1)[0]*e.shock_bp)
                    nb+=1
            expected=sorted(predictions,key=lambda v:(-predictions[v],v))[:2]
            p=picks[picks.date.eq(e.date)]
            forecast=p[p.method.eq("SHOCK")].sort_values("role")
            assert expected==list(forecast.ticker)
            for method,sel in p.groupby("method"):
                for h,start,end in [("PRE",k-6,k-1),("REAZIONE",k-1,k),("POST5",k,k+5),("POST5_LAG",k+1,k+6)]:
                    val=direct_pair(op,ix.get_indexer(sel.ticker),start,end)
                    np.testing.assert_allclose(val,getattr(e,f"{h}_{method}_PAIR"),atol=3e-14,equal_nan=True)
            ne+=1
        reaction=np.log(op[k]/op[k-1])
        history.append((d[k],e.shock_bp,reaction-np.nanmedian(reaction)))
    return dict(market=market,monthly_prefix_and_permutation=trials,independent_monthly_ols=scalars,
                shock_decisions_reproduced=ne,independent_event_betas=nb)


if __name__=="__main__":
    cli=argparse.ArgumentParser();cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--inputs",type=Path,required=True);cli.add_argument("--tr-cache",type=Path,default=Path("cache_tr"))
    args=cli.parse_args()
    q=[check(m,args.out,args.inputs,args.tr_cache) for m in ("USA","EU","TR")]
    (args.out/"QA.json").write_text(json.dumps(q,indent=2)+"\n")
