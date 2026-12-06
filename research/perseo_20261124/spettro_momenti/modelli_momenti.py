"""Fit mensile espandente con offset in e e penalità unitaria su tutti i coefficienti."""
import argparse
import numpy as np
import pandas as pd
from scipy.special import expit, logit
from common import OUT, PREV, KEY, FEATURES, VARIANTS, MARKETS, CUT, load_csv, save
from modelli import logistic

def fit_offset(x,y,w,offset):
    b=np.zeros(x.shape[1])
    def f(v):
        z=offset+x@v
        return w@(np.logaddexp(0,z)-y*z)+.5*v@v
    for _ in range(50):
        p=expit(offset+x@b)
        g=x.T@(w*(p-y))+b
        if abs(g).max()<2e-8: return b
        h=np.eye(len(b))+x.T@((w*p*(1-p))[:,None]*x)
        step=np.linalg.solve(h,g)
        old=f(b)
        for j in range(24):
            new=b-step*2.**(-j)
            if f(new)<=old+1e-13: break
        b=new
    raise RuntimeError("Fit offset senza convergenza")

def weights(frame,mass):
    plans=frame.groupby(["month","market","date"],sort=False).ngroup()
    unique=frame[["month","market","date"]].drop_duplicates().copy()
    unique["w"]=1/(unique.groupby("month").market.transform("nunique") *
                   unique.groupby(["month","market"]).date.transform("size"))
    lookup=unique.set_index(["month","market","date"]).w
    capacity=lookup.reindex(pd.MultiIndex.from_frame(frame[["month","market","date"]])).to_numpy()
    return capacity*mass/pd.Series(mass,index=frame.index).groupby(plans).transform("sum").to_numpy()

def run(span):
    blocks=[]
    for m in MARKETS:
        d=load_csv(PREV/f"distribuzione_{m}_{span}.csv.gz")
        a=load_csv(OUT/f"variabili_{m}_{span}.csv.gz")
        d=d.merge(a[KEY+VARIANTS["COMBINATO"]],on=KEY,validate="one_to_one")
        panel=load_csv(PREV/f"pannello_{m}_{span}.csv.gz")
        d=d.merge(panel[KEY+["incumbent","old","known"]],on=KEY,validate="one_to_one")
        blocks.append(d)
    d=pd.concat(blocks,ignore_index=True)
    d["month"]=d.date.dt.to_period("M")
    d["vol_rank"]=d.groupby(["market","date"]).sigma.rank(method="average",pct=True)-.5
    intercepts=["int_"+m for m in MARKETS]
    for m,col in zip(MARKETS,intercepts): d[col]=d.market.eq(m).astype(float)
    d[FEATURES]=d[FEATURES]-.5
    d["mass"]=d.upper+d.lower
    extra=VARIANTS["COMBINATO"]
    eq=["vol_rank"]+intercepts+extra
    qq=list(FEATURES)+intercepts+extra
    xe=d[eq].to_numpy(); xq=d[qq].to_numpy()
    off=logit(np.clip(2*d.dispersion.to_numpy(),1e-6,1-1e-6))
    result=[]; coeff=[]
    for month,current in d.groupby("month",sort=True):
        train=d[(d.end<month.start_time)&d.upper.notna()]
        ext=train[train.mass>0]
        if ext.month.nunique()<24: continue
        ii=train.index.to_numpy(); jj=ext.index.to_numpy(); pred=current.index.to_numpy()
        we=weights(train,np.ones(len(train)))
        wq=weights(ext,ext.mass.to_numpy())
        assert np.isclose(we.sum(),train.month.nunique()) and np.isclose(wq.sum(),ext.month.nunique())
        yy=train.mass.to_numpy(); target=(ext.upper/ext.mass).to_numpy()
        o=current[KEY+["known","end","old","incumbent","rank","ret","upper","lower"]].copy()
        for rule,added in VARIANTS.items():
            ec=[eq.index(c) for c in ["vol_rank"]+intercepts+added]
            qc=[qq.index(c) for c in list(FEATURES)+intercepts+added]
            be=fit_offset(xe[np.ix_(ii,ec)],yy,we,off[ii])
            bq=logistic(xq[np.ix_(jj,qc)],target,wq)
            o[rule+"_e"]=expit(off[pred]+xe[np.ix_(pred,ec)]@be)
            o[rule+"_q"]=expit(xq[np.ix_(pred,qc)]@bq)
            for key,columns,b in (("e",[eq[i] for i in ec],be),("q",[qq[i] for i in qc],bq)):
                coeff.append(dict(month=str(month),method=rule,part=key,n_months=train.month.nunique(),
                                  last_label=train.end.max(),**dict(zip(columns,b))))
        result.append(o)
    out=pd.concat(result,ignore_index=True).sort_values(KEY).reset_index(drop=True)
    archive=load_csv(PREV/f"previsioni_decili_{span}.csv.gz").sort_values(KEY).reset_index(drop=True)
    pd.testing.assert_frame_equal(out[KEY],archive[KEY])
    err=np.max(abs(out.CALIBRATO_q-archive.conditional))
    assert err<1e-8,err
    out["DIREZIONE_q"]=archive.conditional
    out["DIREZIONE_e"]=archive.dir_upper+archive.dir_lower
    for method in ["DIREZIONE",*VARIANTS]:
        out[method+"_p"]=out[method+"_e"]*out[method+"_q"]
    assert np.max(abs(out.DIREZIONE_p-archive.dir_upper))<1e-12
    save(out,OUT/f"previsioni_{span}.csv.gz")
    save(pd.DataFrame(coeff),OUT/f"coefficienti_{span}.csv.gz")
    print(span,len(out),"max errore q genitore",err,flush=True)

def prefix_check():
    full=load_csv(OUT/"previsioni_full.csv.gz"); sub=load_csv(OUT/"previsioni_prefix.csv.gz")
    comp=full[full.date<=CUT].reset_index(drop=True)
    nonfuture=sub.columns.difference(["end","ret","upper","lower"])
    pd.testing.assert_frame_equal(sub[nonfuture],comp[nonfuture],rtol=1e-10,atol=1e-11)
    assert np.array_equal(sub.end.notna(),comp.end.le(CUT))
    known=sub.end.notna()
    pd.testing.assert_frame_equal(sub.loc[known],comp.loc[known],rtol=1e-10,atol=1e-11)
    cols=[m+"_"+part for m in ["DIREZIONE",*VARIANTS] for part in ["e","q","p"]]
    save(pd.DataFrame([dict(market=m,n=len(g),max_error=abs(g[cols]-comp.loc[g.index,cols]).max().max()) for m,g in sub.groupby("market")]),OUT/"verifica_prefix_previsioni.csv")

if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("span",choices=["full","prefix","controllo"]);s=a.parse_args().span
    prefix_check() if s=="controllo" else run(s)
