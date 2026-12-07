"""Walk-forward incremental feature ablation, relative to AFFINI."""
import sys
import numpy as np
import pandas as pd
from scipy.special import expit,logit
from features import HERE,OUT,FEATURES,a
from stima_affini import data_for,fit_offset,weights,BASE,OWN,PEER
RULES=["AFFINI"]+FEATURES

def fit(span):
    d=data_for(span).merge(a.load_csv(OUT/f"variabili_{span}.csv.gz")[a.KEY+FEATURES],on=a.KEY,validate="one_to_one").sort_values(a.KEY).reset_index(drop=True)
    d["month"]=d.date.dt.to_period("M")
    mk=["int_"+m for m in ["USA","EU","TR"]]
    for k in mk: d[k]=d.market.eq(k[4:]).astype(float)
    cols=mk+BASE+OWN
    offset=logit(np.clip(d.conditional.to_numpy(),1e-6,1-1e-6))
    result=[]
    for month,g in d.groupby("month"):
        tr=d[d.end.lt(month.start_time)&d.mass.gt(0)]
        if tr.month.nunique()<12: continue
        ii,jj=tr.index,g.index
        w=weights(tr,tr.mass.to_numpy())
        y=(tr.upper/tr.mass).to_numpy()
        b=fit_offset(tr[cols].to_numpy(),y,w,offset[ii])
        ltr=offset[ii]+tr[cols].to_numpy()@b
        lte=offset[jj]+g[cols].to_numpy()@b
        c=fit_offset(tr[PEER].to_numpy(),y,w,ltr)
        ltr+=tr[PEER].to_numpy()@c
        lte+=g[PEER].to_numpy()@c
        row=g[a.KEY+["known","end","upper","lower","forward_return","e","risk_decile"]].copy()
        row["AFFINI"]=expit(lte)
        for k in FEATURES:
            c=fit_offset(tr[[k]].to_numpy(),y,w,ltr)
            row[k]=expit(lte+g[[k]].to_numpy()@c)
        result.append(row)
    result=pd.concat(result,ignore_index=True).sort_values(a.KEY).reset_index(drop=True)
    a.save(result,OUT/f"previsioni_{span}.csv.gz")
    return result

def evaluate(d):
    rows=[]
    d=d.copy()
    d["mass"]=d.upper+d.lower
    d=d[d.mass.gt(0)].copy()
    d["target"]=d.upper/d.mass
    for m,g in d.groupby("market"):
        for period,s in [("full",g),("ex2025",g[g.date.dt.year.ne(2025)])]:
            for risk,t in [("all",s),("high",s[s.risk_decile.ge(9)])]:
                for k in FEATURES:
                    delta=(t.AFFINI-t.target)**2-(t[k]-t.target)**2
                    tmp=t.assign(delta=delta*t.mass)
                    by=tmp.groupby("date")[["delta","mass"]].sum()
                    by=by[by.mass.gt(0)]
                    x=(by.delta/by.mass).to_numpy()
                    if not len(x): continue
                    rng=np.random.default_rng(20261207)
                    block=min(3,len(x)); n=len(x)
                    ix=(rng.integers(0,n,size=(2000,int(np.ceil(n/block)),1))+np.arange(block))%n
                    boot=x[ix.reshape(2000,-1)[:,:n]].mean(axis=1)
                    rows.append(dict(market=m,period=period,risk=risk,feature=k,n=n,brier_gain=x.mean(),lo=np.quantile(boot,.025),hi=np.quantile(boot,.975),p_positive=(boot>0).mean()))
    pd.DataFrame(rows).to_csv(OUT/"metriche.csv",index=False)

if __name__=="__main__":
    full,prefix=fit("full"),fit("prefix")
    cols=a.KEY+["known","e","risk_decile"]+RULES
    pd.testing.assert_frame_equal(full.loc[full.date<=a.CUT,cols].reset_index(drop=True),prefix[cols],atol=1e-12,rtol=1e-12)
    evaluate(full)
