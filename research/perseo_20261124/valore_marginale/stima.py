"""Chronological shrinkage estimates and block-resampled decision thresholds."""
import numpy as np
import pandas as pd
from episodi_netti import OUT, FEATURES, load_csv, save

MARKETS=("USA","EU","TR")
RULES=("MEDIA","STIMA","PRUDENTE")


def fit_predict(x,y,weights,query):
    # Refit scaling/imputation independently for each weighted block sample.
    valid=np.isfinite(x)
    filled=np.where(valid,x,0.)
    observed=weights@valid.astype(float)
    mean=(weights@filled)/np.maximum(observed,1e-14)
    var=(weights@(filled**2))/np.maximum(observed,1e-14)-mean**2
    scale=np.sqrt(np.maximum(var,0.))
    good=scale>1e-10
    scale=np.where(good,scale,1.)
    z=np.where(valid[None,:,:],(filled[None,:,:]-mean[:,None,:])/scale[:,None,:],0.)
    z*=good[:,None,:]
    z=np.concatenate((np.ones((*z.shape[:2],1)),z),axis=2)
    lhs=np.einsum("bni,bn,bnj->bij",z,weights,z)
    lhs+=12*np.eye(lhs.shape[-1])[None,:,:]
    rhs=np.einsum("bni,bn,n->bi",z,weights,y)
    coef=np.linalg.solve(lhs,rhs[:,:,None])[:,:,0]
    q=np.where(np.isfinite(query)[None,:,:],(query[None,:,:]-mean[:,None,:])/scale[:,None,:],0.)
    pred=coef[:,:1]+np.einsum("bqi,bi->bq",q*good[:,None,:],coef[:,1:])
    return pred,coef


def forecasts(span):
    data=pd.concat([load_csv(OUT/f"episodi_{m}_{span}.csv") for m in MARKETS]).sort_values(["date","market"]).reset_index(drop=True)
    data["month"]=data.date.dt.to_period("M")
    rng=np.random.default_rng(20261207)
    preds=[];fits=[]
    for month,g in data.groupby("month"):
        tr=data[data.end.lt(month.start_time)&data.y.notna()].copy()
        row=g.copy()
        row["train_n"],row["train_months"]=len(tr),tr.month.nunique()
        row["train_last_end"]=tr.end.max()
        row["formed"]=len(tr)>=30 and tr.month.nunique()>=12
        if row.formed.iloc[0]:
            calendar=pd.period_range(tr.month.min(),tr.month.max(),freq="M")
            idx=calendar.get_indexer(tr.month)
            n=len(calendar)
            nm=tr.groupby("month").market.transform("nunique")
            ng=tr.groupby(["month","market"]).date.transform("size")
            w=1/(nm*ng).to_numpy()
            starts=rng.integers(n,size=(1000,(n+2)//3))
            draws=((starts[:,:,None]+np.arange(3))%n).reshape(1000,-1)[:,:n]
            counts=np.zeros((1000,n),dtype=int)
            np.add.at(counts,(np.arange(1000)[:,None],draws),1)
            weights=np.concatenate([np.ones((1,len(tr))),counts[:,idx]])*w
            x,y,query=tr[FEATURES].to_numpy(),tr.y.to_numpy(),g[FEATURES].to_numpy()
            pp,coef=fit_predict(x,y,weights,query)
            row["MEDIA"]=(w@y)/(w.sum()+12)
            row["STIMA"]=pp[0]
            row["PRUDENTE"]=np.quantile(pp[1:],.2,axis=0)
            fits.append(dict(month=str(month),n=len(tr),**dict(zip(["intercept",*FEATURES],coef[0]))))
        else:
            for rule in RULES: row[rule]=np.nan
        for rule in RULES: row["buy_"+rule]=row[rule].gt(0)
        preds.append(row)
    result=pd.concat(preds).drop(columns="month")
    save(result,OUT/f"previsioni_{span}.csv")
    save(pd.DataFrame(fits),OUT/f"coefficienti_{span}.csv")
    return result


if __name__=="__main__":
    full=forecasts("full")
    prefix=forecasts("prefix")
    compare=["market","date","known","old","new",*FEATURES,"train_n","train_months","train_last_end",
             "formed",*RULES,*["buy_"+k for k in RULES]]
    keys=["date","market"]
    f=full.set_index(keys)
    p=prefix.set_index(keys)
    assert p.index.equals(f[f.index.get_level_values("date")<=pd.Timestamp("2024-06-14")].index)
    pd.testing.assert_frame_equal(full.set_index(keys).loc[p.index].reset_index()[compare],
                                  prefix[compare].reset_index(drop=True),atol=2e-10,rtol=1e-10)
    matured=p[p.y.notna()]
    np.testing.assert_allclose(f.loc[matured.index,"y"],matured.y,atol=2e-10,rtol=1e-10)
    print("Previsioni su prefisso verificate:",len(p),"esiti maturi:",len(matured))
