"""Previsioni degli errori. Le etichette vengono aperte solo per il passato maturo."""
from comune import *
from sklearn.linear_model import LogisticRegression

def design(d, seed):
    suffix="" if seed==SEED else "_"+str(seed)
    q=d["Q"+suffix]
    ten=d.position.gt(0)
    assert (d.groupby(PLAN).position.transform(lambda v: (v>0).sum())==10).all()
    x=d[["position"]+R+["stability","persistence","quality"]+C].copy()
    x["prob"]=q
    x["distanza"]=abs(q-.5)
    x["su"]=(q>.5).astype(float)
    x["stima"]=d["r_Q"+suffix]
    x["mod_stima"]=abs(x["stima"])
    x["titolare"]=d.slot.notna().astype(float)
    x["quota_su"]=x.su.where(ten).groupby([d.market,d.date]).transform("mean")
    x["EU"]=d.market.eq("EU").astype(float)
    x["TR"]=d.market.eq("TR").astype(float)
    x["accordo"]=((d.d_sign>0)==(q>.5)).astype(float).where(d.d_sign.notna())
    for name,cols in [("R",R),("P",P),("C",C)]:
        x["gap"+name]=x[cols].isna().any(axis=1).astype(float)
    rng=np.random.default_rng(20261214)
    ix=np.arange(len(d))
    for _,g in d.groupby(PLAN):
        ix[g.index]=rng.permutation(g.index)
    extra=BLOCKS["C"][len(B):]
    x[["mix_"+c for c in extra]]=x[extra].to_numpy()[ix]
    return x

def scale(x,i,j,w):
    a=x[i]
    ok=np.isfinite(a)
    n=w@ok
    mu=(w@np.where(ok,a,0))/np.where(n>0,n,1)
    sd=np.sqrt(w@np.where(ok,(a-mu)**2,0)/np.where(n>0,n,1))
    sd=np.where(sd>1e-10,sd,1.)
    def apply(t):
        return np.clip(np.where(np.isfinite(t),(t-mu)/sd,0),-4,4)
    return apply(a),apply(x[j]),mu,sd

def estimate(d,y,seed,only=None):
    """d contiene i segnali disponibili. Gli esiti sono separati nella tabella y."""
    suff="" if seed==SEED else "_"+str(seed)
    assert d[KEY+["h"]].equals(y[KEY+["h"]])
    assert (d.prior<d.date).all() and (d.latest<d.cut).all() and (d.cut<=d.date).all()
    x=design(d,seed)
    assert x[B].notna().all().all()
    out=[]; training=[]; coeff=[]
    test=d[d.date>=START]
    for cut,g in test.groupby("cut"):
        if only is not None and cut!=only:
            continue
        assert cut==pd.Period(cut,freq="Q").start_time.strftime("%Y-%m-%d")
        mature=(y.end<cut)&(d.position>0)&(d.date<cut)
        tr=d[mature & y.valid]
        n=tr.groupby("market").date.nunique()
        assert len(n)==3 and n.min()>=12 and tr.groupby(PLAN).size().eq(10).all()
        w=(1/(3*tr.groupby("market").date.transform("nunique")*
                 tr.groupby(PLAN).ticker.transform("size"))).to_numpy()
        np.testing.assert_allclose(pd.Series(w,index=tr.index).groupby(tr.market).sum(),1/3)
        i,j=tr.index,g.index
        fit=y.loc[i]
        assert (fit.end<cut).all() and (fit.end>tr.date).all()
        assert fit[["positivo","ae"+suff]].notna().all().all()
        err=(x.loc[i,"su"]!=fit.positivo).astype(int)
        ae=fit["ae"+suff].to_numpy()
        info=dict(h=d.h.iloc[0],seed=seed,cut=cut,latest_end=fit.end.max(),
                  train=len(tr),test=len(g),**n.to_dict())
        training.append(info)
        score=g[KEY+["h","position","slot","archive_fallback","prior","cut"]].copy()
        score["seed"]=seed
        score["prob"]=x.loc[j,"prob"]
        score["ret_pred"]=x.loc[j,"stima"]
        score["Grezzo"]=.5-x.loc[j,"distanza"]
        score["Storico"]=g.market.map(err.groupby(tr.market).mean())
        score["ma_Storico"]=g.market.map(fit["ae"+suff].groupby(tr.market).mean())
        for name,cols in BLOCKS.items():
            a,b,mu,sd=scale(x[cols].to_numpy(float),i,j,w)
            lr=LogisticRegression(C=10.,max_iter=1000,tol=1.e-10,solver="lbfgs")
            lr.fit(a,err.to_numpy(),sample_weight=w)
            assert lr.n_iter_[0]<1000
            score[name]=lr.predict_proba(b)[:,1]
            A=np.column_stack([np.ones(len(i)),a])
            pen=np.diag([0.]+[.1]*len(cols))
            beta=np.linalg.solve((A.T*w)@A+pen,(A.T*w)@ae)
            score["ma_"+name]=np.maximum(beta[0]+b@beta[1:],0.)
            if seed==SEED:
                for c,mean,std,bl,br in zip(["const"]+cols,[0]+list(mu),[1]+list(sd),
                                     np.r_[lr.intercept_,lr.coef_[0]],beta):
                    coeff.append((info["h"],cut,name,c,mean,std,bl,br))
        assert score[ALL+["ma_"+c for c in ["Storico"]+MODELS]].notna().all().all()
        out.append(score)
    return pd.concat(out,ignore_index=True),pd.DataFrame(training),coeff

def main():
    d=read(DATA/"segnali.csv.gz")
    y=read(DATA/"esiti.csv.gz")
    assert not d.duplicated(KEY+["h"]).any()
    assert not set(["ret","end","valid","positivo","ae"]).intersection(d)
    f=[];info=[];co=[]
    for h in H:
        ex=d[d.h==h].reset_index(drop=True)
        ey=y[y.h==h].reset_index(drop=True)
        for seed in [SEED,11,37]:
            s,t,c=estimate(ex,ey,seed)
            f.append(s);info.append(t);co.extend(c)
    save(pd.concat(f),OUT/"previsioni.csv.gz")
    save(pd.concat(info),OUT/"stime.csv")
    save(pd.DataFrame(co,columns=["h","cut","model","feature","mu","sd","logit","ridge"]),
         OUT/"coefficienti.csv.gz")
    print("Previsioni per seme",len(pd.concat(f))//3)

if __name__=="__main__":
    main()
