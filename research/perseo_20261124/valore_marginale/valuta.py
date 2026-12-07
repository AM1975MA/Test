"""Portfolio and prediction diagnostics on paired dates, shared block bootstrap."""
from pathlib import Path
import numpy as np
import pandas as pd
from episodi_netti import OUT, PARENT, load_csv, save
from stima import RULES, MARKETS
from episodi import rotations

MODELS=("STIMA","PRUDENTE")
TR_DATES=pd.to_datetime(["2023-02-09","2024-10-02","2024-11-04"])


def joint(groups, expected=24):
    keys=list(groups)
    periods=[s.index.to_period("M") for s in groups.values()]
    months=pd.period_range(min(x.min() for x in periods),max(x.max() for x in periods),freq="M")
    rng=np.random.default_rng(20261207)
    starts=rng.integers(len(months),size=(12000,(len(months)+5)//6))
    ix=((starts[:,:,None]+np.arange(6))%len(months)).reshape(len(starts),-1)[:,:len(months)]
    rows=[];zs=[]
    for key in keys:
        d=groups[key]
        tally=d.groupby(d.index.to_period("M")).agg(["sum","count"]).reindex(months,fill_value=0)
        nn=tally["count"].to_numpy()[ix].sum(axis=1)
        vals=np.divide(tally["sum"].to_numpy()[ix].sum(axis=1),nn,
                       out=np.full(len(ix),np.nan),where=nn>0)
        se=np.nanstd(vals,ddof=1)
        z=(vals-d.mean())/se if se>1e-14 else np.where(np.isfinite(vals),0.,np.nan)
        zs.append(z)
        rows.append(dict(zip(("tipo","market","method","base"),key),n=len(d),delta=d.mean(),se=se))
    good=np.isfinite(zs).all(axis=0)
    assert good.mean()>.99 and len(rows)==expected
    crit=np.quantile(np.abs(zs)[:,good].max(axis=0),.95)
    out=pd.DataFrame(rows)
    out["low"]=out.delta-crit*out.se
    out["high"]=out.delta+crit*out.se
    out["bootstrap_n"]=good.sum()
    return out


def evaluate():
    pred=load_csv(OUT/"previsioni_full.csv")
    scored=pred[pred.formed & pred.y.notna()]
    records=[];groups={};cal=[];switches=[];diagnostics=[]
    for m in MARKETS:
        s=scored[scored.market==m].set_index("date")
        for rule in ("ZERO","MEDIA","STIMA"):
            obs=s[rule] if rule!="ZERO" else pd.Series(0.,index=s.index)
            mse=((obs-s.y)**2).mean()
            cal.append(dict(market=m,method=rule,n=len(obs),mse=mse,rmse=np.sqrt(mse),predicted=obs.mean(),
                       realized=s.y.mean(),mae=(obs-s.y).abs().mean(),
                       correct_sign=((obs>0)==(s.y>0)).mean(),positive=(obs>0).sum()))
        sq=(s.STIMA-s.y)**2
        for ref,loss in [("ZERO",s.y**2),("MEDIA",(s.MEDIA-s.y)**2)]:
            groups["mse",m,"STIMA",ref]=sq-loss
        for rule in RULES:
            approved=s["buy_"+rule]
            for label,seg in [("accettato",s[approved]),("respinto",s[~approved])]:
                switches.append(dict(market=m,method=rule,decisione=label,n=len(seg),
                          profittevoli=(seg.y>0).sum(),mean_y=seg.y.mean(),sum_y=seg.y.sum()))
        clock=rotations("selezione_regionale.csv",m).index
        native=load_csv(PARENT/f"nav_momenti_{m}.csv.gz")
        new=load_csv(OUT/f"nav_valore_{m}.csv.gz")
        ref=load_csv(PARENT/f"conti_momenti_{m}.csv.gz")
        stats=load_csv(OUT/f"conti_valore_{m}.csv.gz")
        nav=pd.concat([new,native[native.method.isin(["COMBINATO","DIREZIONE"])]])
        stats=pd.concat([stats,ref[ref.method.isin(["COMBINATO","DIREZIONE"])]])
        for (fee,lag),g in nav.groupby(["bps","lag"]):
            curves=g.pivot(index="date", columns="method",values="nav")
            parent=native[(native.method=="U109")&(native.bps==fee)&(native.lag==lag)].set_index("date")
            np.testing.assert_allclose(curves.U109,parent.nav,atol=2e-6,rtol=0.)
            common=curves.reindex(clock)
            assert len(clock)==83 and common.notna().all().all()
            r=np.log(common.shift(-1)/common).iloc[:-1]
            for (method,vs) in [(method,vs) for method in MODELS for vs in ("U109","COMBINATO","MEDIA")]:
                if (fee,lag)==(15,0):
                    groups["log_mensile",m,method,vs]=r[method]-r[vs]
            r["end"]=clock[1:]
            r.index.name="date"
            diagnostics.append(r.reset_index().assign(market=m,bps=fee,lag=lag))
            for phase,mask in [("full",np.ones(len(r),bool)),("dal2024",r.index.year>=2024),
                               ("senza2025",r.index.year!=2025),("pre2024",r.index.year<2024)]:
                q=r[mask]
                interval=(q.end-q.index.to_series()).dt.days.sum()/365.2425
                ann=np.expm1(q.drop(columns="end").sum()/interval)
                for rule,x in ann.items():
                    row=dict(market=m,bps=fee,lag=lag,phase=phase,method=rule,n=len(q),cagr=x,
                             vs_U109=x-ann["U109"],vs_COMBINATO=x-ann["COMBINATO"],vs_MEDIA=x-ann["MEDIA"],
                             vs_SEMPRE_MATURO=x-ann["SEMPRE_MATURO"])
                    if phase in ("full","dal2024","pre2024"):
                        same=stats[(stats.bps==fee)&(stats.lag==lag)&(stats.phase==phase)].set_index("method")
                        assert abs(x-same.at[rule,"cagr"])<2e-10
                        row.update(maxdd=same.at[rule,"maxdd"],dd_delta=same.at[rule,"maxdd"]-same.at["U109","maxdd"],
                               orders=same.at[rule,"orders"],stops=same.at[rule,"stops"])
                    records.append(row)
    ci=joint(groups)
    extended=groups.copy()
    monthly=pd.concat(diagnostics)
    for m in MARKETS:
        frame=monthly[(monthly.market==m)&(monthly.bps==15)&(monthly.lag==0)].set_index("date")
        extended["log_mensile",m,"MEDIA","U109"]=frame.MEDIA-frame.U109
    posterior=joint(extended,27)
    save(posterior[posterior.method.eq("MEDIA")],OUT/"intervalli_media_esplorativi.csv")
    stats=pd.DataFrame(records)
    selected=[]
    for m in MARKETS:
        for rule in MODELS:
            z=stats[(stats.market==m)&(stats.method==rule)].set_index(["bps","lag","phase"])
            base=z.loc[(15,0,"full")]
            bound=ci[(ci.tipo=="log_mensile")&(ci.market==m)&(ci.method==rule)&(ci.base=="U109")].iloc[0].low
            gates=dict(growth=base.vs_U109>=.02,dd=base.dd_delta>=-.02,ci_favorable=bound>0,
                       dal2024=z.loc[(15,0,"dal2024"),"vs_U109"]>0,
                       senza2025=z.loc[(15,0,"senza2025"),"vs_U109"]>0,
                       costo30=z.loc[(30,0,"full"),"vs_U109"]>0,ritardo=z.loc[(15,1,"full"),"vs_U109"]>0)
            selected.append(dict(market=m,method=rule,**gates,supera=all(gates.values())))
    for name,data in [("scenari",stats),("intervalli_24",ci),("qualita",pd.DataFrame(cal)),("cambi",pd.DataFrame(switches)),
            ("decisioni",pd.DataFrame(selected)),("mensili",pd.concat(diagnostics)),("tre_episodi_TR",pred[
            pred.market.eq("TR")&pred.date.isin(TR_DATES)])]:
        save(data,OUT/(name+".csv"))


if __name__=="__main__":
    evaluate()
