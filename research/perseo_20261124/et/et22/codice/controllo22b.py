"""Verifica esplorativa ET22B. La probabilità di partenza resta un offset fisso."""
from stima22 import design, scale
from valuta22 import panel, bounds
from comune import *
from scipy.optimize import minimize
from scipy.special import expit,logit

def offset(d,y,seed):
    assert d[KEY+["h"]].equals(y[KEY+["h"]])
    x=design(d,seed)
    cols=BLOCKS["C"][len(B):]
    base=np.minimum(x.prob,1-x.prob).to_numpy()
    off=logit(base.clip(1e-10,1-1.e-10))
    estimates=[]; fits=[]
    for cut,g in d[d.date>=START].groupby("cut"):
        train=d[(y.end<cut)&(d.position>0)&y.valid]
        i,j=train.index,g.index
        assert y.loc[i,"end"].max()<cut<=g.date.min()
        assert train.groupby("market").date.nunique().min()>=12
        w=1/(3*train.groupby("market").date.transform("nunique").to_numpy()*10)
        assert np.isclose(w.sum(),1)
        a,b,_,_=scale(x[cols].to_numpy(float),i,j,w)
        err=(x.loc[i,"su"]!=y.loc[i,"positivo"]).astype(float).to_numpy()
        def objective(beta):
            z=off[i]+a@beta
            loss=w@(np.logaddexp(0,z)-err*z)+.05*(beta@beta)
            grad=(w*(expit(z)-err))@a+.1*beta
            return loss,grad
        fit=minimize(objective,np.zeros(len(cols)),jac=True,method="L-BFGS-B",
                     options=dict(ftol=1.e-14,gtol=1.e-10,maxiter=500))
        assert fit.success and np.max(np.abs(fit.jac))<1.e-6
        estimates.append(g[KEY+["h"]].assign(seed=seed,offset=expit(off[j]+b@fit.x)))
        fits.append(dict(h=g.h.iloc[0],cut=cut,seed=seed,**dict(zip(cols,fit.x))))
    return pd.concat(estimates),fits

def main():
    s=read(DATA/"segnali.csv.gz"); y=read(DATA/"esiti.csv.gz")
    preds=[];fits=[]
    for h in H:
        for seed in [SEED,11,37]:
            q,r=offset(s[s.h==h].reset_index(drop=True),y[y.h==h].reset_index(drop=True),seed)
            preds.append(q);fits.extend(r)
    pred=pd.concat(preds)
    save(pred,OUT/"offset_previsioni.csv.gz");save(pd.DataFrame(fits),OUT/"offset_fit.csv")
    _,d=panel()
    months=read(DATA/"mesi.csv").month
    f=d.merge(pred,on=KEY+["h","seed"],validate="1:1").sort_values(
        ["seed","h","market","date","position","ticker"])
    assert len(d)==len(f)
    f=f[f.month.isin(months)].copy()
    assert f.valid.all()
    keys=["seed","h","market","month"]
    f["flag_offset"]=f.groupby(keys).offset.rank(ascending=False,method="first")<=2
    rows=[]
    for k,g in f.groupby(keys):
        rec=dict(zip(keys,k))
        assert len(g)==10
        for model in ["Grezzo","C","offset"]:
            diff=g.err-g[model]
            flag=g["flag_"+model]
            assert flag.sum()==2
            rec["brier_"+model]=(diff**2).mean()
            rec["quota_"+model]=diff.mean()**2
            rec["entro_"+model]=diff.var(ddof=0)
            rec["hits_"+model]=int(g.err[flag].sum())
            rec["lift_"+model]=g.err[flag].mean()-g.err[~flag].mean()
        rows.append(rec)
    r=pd.DataFrame(rows)
    r["gain"]=r.brier_Grezzo-r.brier_offset
    r["penalty"]=r.brier_C-r.brier_Grezzo
    r["quota"]=r.quota_C-r.quota_Grezzo
    r["entro"]=r.entro_C-r.entro_Grezzo
    np.testing.assert_allclose(r.penalty,r.quota+r.entro,atol=1e-13)
    save(r,OUT/"offset_mese.csv")
    t=r[r.seed==SEED].pivot(index="month",columns=["market","h"],values="gain")
    assert t.shape==(31,6)
    b=bounds(t,6,"ordinato")
    v=r.groupby(keys[:3]).mean(numeric_only=True).reset_index()
    v=v.merge(b[["h","market","l95","u95"]].assign(seed=SEED),on=keys[:3],how="left")
    for model in ["Grezzo","C","offset"]:
        v["hits_"+model]=np.rint(v["hits_"+model]*31).astype(int)
    save(v,OUT/"offset.csv")
    print(v[v.seed==SEED][["market","h","gain","l95","u95","hits_Grezzo","hits_offset",
                            "penalty","quota","entro","lift_Grezzo"]].round(6).to_string(index=False))

if __name__=="__main__":
    main()
