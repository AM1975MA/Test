"""Confronto locale e appaiato tra memoria della famiglia e secondo ETF distinto."""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
sys.path.insert(0,str(HERE.parent/"u65"))
from addestra_tr import FEATURES, JULY, REFERENCE, coefficients, monthly_moments

MODELS = ("BASE","FAMIGLIA","SECONDO","INSIEME")
METRICS = ("vincenti","peggiori","saldo","percentile","rendimento")


def local_scores(panel):
    x=panel["x"][:,:,:5].astype(float)
    y=panel["y"][:,:,0]
    rep=panel["representative"]
    ends=pd.DatetimeIndex(panel["end"])
    known=pd.DatetimeIndex(panel["known"])
    dates=pd.DatetimeIndex(panel["dates"])
    frozen=known[dates.get_loc(JULY)]
    grams,grad=monthly_moments(x,y,(rep>=0).astype(int),"FAMIGLIE")
    errors=np.full_like(y,np.nan)
    records=[]
    for t,date in enumerate(dates):
        cutoff=min(known[t],frozen)
        mature=np.flatnonzero(ends<cutoff)
        if len(mature)<12:
            continue
        base=x[t]@coefficients(grams,grad,mature)
        if len(mature)>=24:
            train=mature[-36:]
            same=(x[train,:,1]>=0)==(x[t,:,1]>=0)[None,:]
            valid=same & np.isfinite(errors[train])
            n=valid.sum(axis=0)
            correction=np.where(valid,errors[train],0.).sum(axis=0)/(12+n)
            records.append((t,base,base+correction,n,ends[mature[-1]],len(mature)))
        if ends[t]<frozen:
            good=np.isfinite(y[t])&np.isfinite(base)
            errors[t,good]=(rankdata(y[t,good])-.5)/good.sum()-.5-base[good]
    return records


def corr_pair(a,b):
    joint=np.isfinite(a)&np.isfinite(b)
    n=int(joint.sum())
    if n<50:
        return n,np.nan
    a,b=a[joint],b[joint]
    if np.ptp(a)==0 or np.ptp(b)==0:
        return n,np.nan
    return n,float(np.corrcoef(a,b)[0,1])


def choose_b(order,lookup):
    first=order[0]
    rows=[]
    for i,other in enumerate(order[1:],2):
        n,r=lookup(first,other)
        rows.append((first,other,i,n,r))
        if n>=50 and np.isfinite(r) and r<=.70:
            return other,False,rows
    return order[1],True,rows


def summary(df,models=MODELS):
    rows=[]
    for (period,lag),group in df.groupby(["periodo","ritardo"]):
        base=group[group.modello.eq("BASE")].set_index("data")
        for model in models:
            var=group[group.modello.eq(model)].set_index("data")
            paired=base.completo & var.completo
            for metric in METRICS:
                old=base.loc[paired,metric].to_numpy()
                new=var.loc[paired,metric].to_numpy()
                delta=new-old
                n=len(delta)
                low,high=np.nan,np.nan
                if n>=24:
                    rng=np.random.default_rng(6601)
                    starts=rng.integers(n,size=(5000,(n+5)//6))
                    blocks=(starts[:,:,None]+np.arange(6))%n
                    low,high=np.quantile(delta[blocks.reshape(5000,-1)[:,:n]].mean(axis=1),[.025,.975])
                rows.append(dict(periodo=period,ritardo=lag,modello=model,metrica=metric,mesi_previsti=len(base),
                                 mesi_appaiati=n,base=old.mean(),variante=new.mean(),delta=delta.mean(),
                                 totale_base=old.sum(),totale_variante=new.sum(),basso=low,alto=high))
    return pd.DataFrame(rows)


def run(price_file=None):
    with np.load(REFERENCE/"PANNELLO_MENSILE.npz") as source:
        panel=dict(source)
    names,ids,rep=panel["families"],panel["isin"],panel["representative"]
    prepare=price_file is not None
    if prepare:
        with np.load(price_file) as p:
            daily=pd.DatetimeIndex(p["dates"])
            prices=p["close"]
            np.testing.assert_array_equal(p["names"],ids)
    else:
        saved=pd.read_csv(RESULTS/"CORRELAZIONI.csv").set_index(["data","A","candidato"],verify_integrity=True)
    records=local_scores(panel)
    decisions=[]
    evidence=[]
    for t,base,adjusted,n,train_end,months in records:
        date=pd.Timestamp(panel["dates"][t])
        stamp=date.strftime("%Y-%m-%d")
        known=pd.Timestamp(panel["known"][t])
        assert train_end<known<date
        if prepare:
            j=daily.get_loc(known)
            window=np.diff(np.log(prices[j-63:j+1]),axis=0)
        def lookup(a,b):
            ai,bi=rep[t,a],rep[t,b]
            if prepare:
                return corr_pair(window[:,ai],window[:,bi])
            row=saved.loc[(stamp,ids[ai],ids[bi])]
            return int(row.osservazioni),float(row.correlazione)
        pairs={}
        for score,regular,filtered in ((base,"BASE","SECONDO"),(adjusted,"FAMIGLIA","INSIEME")):
            active=np.flatnonzero(np.isfinite(score))
            np.testing.assert_array_equal(active,np.flatnonzero(rep[t]>=0))
            order=active[np.lexsort((names[active],-score[active]))]
            first=order[0]
            other,fallback,trace=choose_b(order,lookup)
            for a,b,pos,count,r in trace:
                evidence.append(dict(data=stamp,A=ids[rep[t,a]],candidato=ids[rep[t,b]],
                                     osservazioni=count,correlazione=r))
            pairs[regular]=(first,order[1],False,2)
            pairs[filtered]=(first,other,fallback,len(trace)+1 if not fallback else 2)
        for lag in (0,1):
            y=panel["y"][t,:,lag]
            good=np.isfinite(y)&(rep[t]>=0)
            pct=np.full(len(y),np.nan)
            pct[good]=(rankdata(y[good])-.5)/good.sum()
            for model,(a,b,fallback,pos) in pairs.items():
                assert a!=b and rep[t,a]!=rep[t,b]
                ix=[a,b]
                complete=np.isfinite(pct[ix]).all()
                winners=(pct[ix]>=.75).sum() if complete else np.nan
                losers=(pct[ix]<.25).sum() if complete else np.nan
                decisions.append(dict(data=stamp,periodo="STORIA" if date<JULY else "LUG_OTT",ritardo=lag,
                    modello=model,A=ids[rep[t,a]],B=ids[rep[t,b]],famiglia_A=names[a],famiglia_B=names[b],
                    percentile_A=pct[a],percentile_B=pct[b],vincenti=winners,peggiori=losers,saldo=winners-losers,
                    percentile=pct[ix].mean(),rendimento=np.expm1(y[ix]).mean(),completo=complete,
                    posto_B=pos,ripiego=fallback,storia_A=n[a],storia_B=n[b],ultimo_esito=train_end,mesi_fit=months))
    df=pd.DataFrame(decisions)
    if prepare:
        ev=pd.DataFrame(evidence).drop_duplicates()
        assert not ev.duplicated(["data","A","candidato"]).any()
        ev.to_csv(RESULTS/"CORRELAZIONI.csv",index=False,float_format="%.17g")
    df.to_csv(RESULTS/"SCELTE.csv",index=False,float_format="%.12g")
    summary(df).to_csv(RESULTS/"CONFRONTI.csv",index=False,float_format="%.12g")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--prezzi",type=Path)
    run(cli.parse_args().prezzi)
