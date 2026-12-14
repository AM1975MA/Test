"""Verifica appaiata su calendari comuni ed esiti maturi."""
from comune import *
from scipy.stats import rankdata
from scipy.special import xlogy

TESTS=[("C","B"),("P","B"),("C","P")]

def panel():
    s=read(OUT/"previsioni.csv.gz")
    y=read(DATA/"esiti.csv.gz")
    v=read(DATA/"segnali.csv.gz")
    join=KEY+["h"]
    a=s.merge(y,on=join,how="left",validate="m:1")
    a=a.merge(v[join+["stability","vel_media","energia","scarto"]],on=join,
              how="left",validate="m:1")
    a["month"]=a.date.str[:7]
    assert len(a)==len(s) and not a.duplicated(join+["seed"]).any()
    assert a.valid.notna().all()
    assert (a.loc[a.valid,"end"]>a.loc[a.valid,"date"]).all()
    a["err"]=((a.prob>.5)!=a.positivo).astype(float).where(a.valid)
    a["abs_err"]=np.select([a.seed==11,a.seed==37],[a.ae_11,a.ae_37],default=a.ae)
    a=a.sort_values(["seed","h","market","date","position","ticker"])
    assert a.loc[a.valid,["err","abs_err"]].notna().all().all()
    d=a[a.position>0].copy()
    g=d.groupby(["seed","h"]+PLAN)
    assert g.size().eq(10).all()
    for model in ALL:
        d["flag_"+model]=g[model].rank(ascending=False,method="first")<=2
    d["high"]=d.stability>=g.stability.transform("median")
    d["fast"]=d.vel_media>=g.vel_media.transform("median")
    return a,d

def bounds(t,block,calendar):
    obs=len(t)
    if calendar=="con_lacune":
        t=t.reindex(pd.period_range(t.index.min(),t.index.max(),freq="M").astype(str))
    n=len(t)
    rng=np.random.default_rng(20261214)
    start=rng.integers(n,size=(12000,(n+block-1)//block))
    idx=((start[:,:,None]+np.arange(block))%n).reshape(12000,-1)[:,:n]
    values=t.to_numpy()
    sample=np.nanmean(values[idx],axis=1)
    est=np.nanmean(values,axis=0)
    se=sample.std(0,ddof=1)
    crit=np.quantile(np.max(abs((sample-est)/se),axis=1),.95)
    return t.columns.to_frame(index=False).assign(block=block,calendar=calendar,
               months=obs,delta=est,l95=est-crit*se,u95=est+crit*se,se=se,critical=crit,
               mde80_approx=(crit+.84162123)*se)

def metrics(g,scope):
    n=len(g); y=g.err.to_numpy()[:,None]; p=g[ALL].to_numpy()
    pos=int(y.sum());neg=n-pos
    count=g.date.nunique()
    assert n==count*(2 if scope=="Titolari" else 10)
    auc=((rankdata(p,axis=0)[y[:,0]>0].sum(0)-pos*(pos+1)/2)/(pos*neg)
         if pos*neg else np.full(len(ALL),np.nan))
    q=p.clip(1e-12,1-1e-12)
    z=pd.DataFrame(dict(model=ALL,n=n,months=count,errors=pos,mean=p.mean(0),
       brier=((y-p)**2).mean(0),auc=auc,logloss=-(xlogy(y,q)+xlogy(1-y,1-q)).mean(0)))
    z["gain_B"]=z.loc[ALL.index("B"),"brier"]-z.brier
    if scope!="Titolari":
        flags=g[["flag_"+x for x in ALL]].to_numpy()
        total=flags.sum(0); assert (total==2*count).all()
        hits=(flags*y).sum(0).astype(int)
        z=z.assign(alerts=total,hits=hits,false_alerts=total-hits,missed=pos-hits,
                   precision=hits/total,recall=hits/pos if pos else np.nan,
                   rest=(pos-hits)/(n-total),lift=hits/total-(pos-hits)/(n-total))
        z["swaps_B"]=np.sum(flags & ~flags[:,[ALL.index("B")]],axis=0)
        z["unseen_B"]=np.sum(flags & ~flags[:,[ALL.index("B")]] & (y==1),axis=0)
        z["lost_B"]=np.sum(~flags & flags[:,[ALL.index("B")]] & (y==1),axis=0)
    names=["Storico"]+MODELS
    actual=g.abs_err.to_numpy()[:,None]
    est=g[["ma_"+m for m in names]].to_numpy()
    loss=((est-actual)**2).mean(0)
    r=pd.DataFrame(dict(model=names,n=n,months=count,mse=loss,rmse=np.sqrt(loss),
         mae=abs(est-actual).mean(0),gain_mse_B=loss[names.index("B")]-loss,
         relative_mse_B=1-loss/loss[names.index("B")]))
    return z,r

def main():
    a,d=panel()
    months=read(DATA/"mesi.csv")
    common=months.loc[months.month>=START[:7],"month"].tolist()
    separate=months.loc[months.nonoverlap,"month"].tolist()
    assert len(common)==31
    dt=d[(d.seed==SEED)&d.month.isin(common)].copy()
    assert len(dt)==31*3*2*10 and dt.valid.all()
    out=[];reg=[]
    for scope,tmp in [("ORIG",d[d.valid]),("Titolari",a[a.valid&a.slot.notna()])]:
        for (m,h,seed),g in tmp.groupby(["market","h","seed"]):
            s=g[g.month.isin(common)]
            sets={"Comuni":s}
            if seed==SEED:
                sets.update(Tutte=g,Separate=s[s.month.isin(separate)],
                    Dal2024=s[s.date>="2024-01-01"],Senza_recuperi=s[~s.archive_fallback])
                for year,t in s.groupby(s.date.str[:4]):
                    sets[year]=t
            for sample,v in sets.items():
                z,r=metrics(v,scope)
                tag=dict(market=m,h=h,seed=seed,scope=scope,sample=sample)
                out.append(z.assign(**tag));reg.append(r.assign(**tag))
    metrics_all=pd.concat(out,ignore_index=True)
    save(metrics_all,OUT/"metriche.csv");save(pd.concat(reg),OUT/"importi.csv")
    by=["market","h","date"]
    detail=dt[by+["month","end","ticker","position","err","abs_err","prob","ret_pred"]+
              ALL+["flag_"+k for k in ALL]].copy()
    save(detail,OUT/"avvisi.csv.gz")
    for model in ALL:
        dt["loss_"+model]=(dt.err-dt[model])**2
        dt["hit_"+model]=(dt.err*dt["flag_"+model]).astype(int)
    dt["added"]=(dt.flag_C&~dt.flag_B).astype(int)
    dt["newhits"]=dt.added*dt.err
    dt["lost"]=(dt.flag_B&~dt.flag_C)*dt.err
    aggs={**{"loss_"+m:"mean" for m in ALL},**{"hit_"+m:"sum" for m in ALL},
          "err":"sum","added":"sum","newhits":"sum","lost":"sum"}
    per=dt.groupby(by+["month"]).agg(aggs).reset_index()
    deltas=[]
    for left,right in TESTS:
        label=left+"_"+right
        per[label]=per["loss_"+right]-per["loss_"+left]
        deltas.append(label)
    save(per,OUT/"mensile.csv")
    t=per.pivot(index="month",columns=["h","market"],values=deltas)
    t.columns.names=["contrast","h","market"]
    assert t.shape==(31,18) and t.notna().all().all()
    graph=pd.concat([bounds(t,b,c) for b in [6,3,12] for c in ["ordinato","con_lacune"]])
    sens=pd.DataFrame(dict(best=t.idxmax(),worst=t.idxmin(),best_gain=t.max(),
       wins=(t>0).sum(),without_best=(t.sum()-t.max())/(len(t)-1),
       separate=t.loc[t.index.isin(separate)].mean(),months_sep=t.index.isin(separate).sum(),
       first_negative=t.apply(lambda s:s[s<0].index.min())))
    bands=graph.merge(sens.reset_index(),on=list(t.columns.names),validate="m:1")
    save(bands,OUT/"bande.csv")
    rows=[]
    for (m,h),g in dt.groupby(["market","h"]):
        z=g.dropna(subset=["stability","vel_media"])
        for high in (True,False):
            sel=z[z.high==high]
            for fast,u in sel.groupby("fast"):
                rows.append(dict(market=m,h=h,high=high,fast=fast,n=len(u),dates=u.date.nunique(),
                    excluded=len(g)-len(z),wrong=u.err.sum(),wrong_rate=u.err.mean(),
                    median_deg_day=np.rad2deg(u.vel_media.median()),mae_Q=u.abs_err.mean(),
                    delta=u.loss_B.mean()-u.loss_C.mean(),avg_stability=u.stability.mean()))
    save(pd.DataFrame(rows),OUT/"moto.csv")
    cols=["market","h","n","errors","model","brier","auc","hits","precision","rest","gain_B"]
    pr=metrics_all.query("scope=='ORIG' & sample=='Comuni' & seed==20261213")
    print(pr[cols].round(5).to_string(index=False))
    print(bands.query("block==6 & calendar=='ordinato' & contrast=='C_B'").to_string(index=False))

if __name__=="__main__":
    main()
