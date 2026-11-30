"""Previsioni mensili del quarto migliore per il paniere TR deduplicato."""
import argparse
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression

HERE=Path(__file__).resolve().parent
OUT=HERE/"results"
PARENT=HERE.parent
sys.path.insert(0,str(PARENT/"u64"))
sys.path.insert(0,str(PARENT/"u67"))
from ranking_tr import signals
from veto import scegli_coppia

FEATURES=["mom21","mom63","mom126","vol63","drawdown","forza21","forza63","rialzi21","vicini21",
          "ampiezza63","vol_mediana"]+["ampiezza_x_"+f for f in ["mom21","mom63","mom126","vol63","drawdown"]]


def load_panel():
    with np.load(PARENT/"u64/results/PANNELLO_MENSILE.npz") as s:
        return dict(s)


def make_extras(panel, price_path):
    with np.load(price_path) as z:
        daily=pd.DatetimeIndex(z["dates"])
        close=z["close"]
        np.testing.assert_array_equal(z["names"],panel["isin"])
    all_extra=np.full((*panel["representative"].shape,6),np.nan,dtype=np.float32)
    for t,stamp in enumerate(panel["known"]):
        day=daily.get_loc(pd.Timestamp(stamp))
        rep=panel["representative"][t]
        keep=np.flatnonzero(rep>=0)
        prices=close[day-128:day+1,rep[keep]]
        raw,passes=signals(prices,128)
        assert passes.all()
        ret=np.diff(np.log(prices[-64:]),axis=0)
        good=np.isfinite(ret)
        centered=np.where(good,ret-np.nanmean(ret,axis=0),0.)
        scale=np.linalg.norm(centered,axis=0)
        usable=(good.sum(axis=0)>=50)&(scale>0)
        scaled=centered/np.where(scale>0,scale,1.)
        similarities=scaled.T@scaled
        similarities[:,~usable]=-np.inf
        np.fill_diagonal(similarities,-np.inf)
        confirmation=np.full(len(keep),np.nan)
        for j in np.flatnonzero(usable):
            # keep is alphabetically ordered by family, a stable sort handles ties.
            neighbors=np.argsort(-similarities[j],kind="stable")[:3]
            if np.isfinite(similarities[j,neighbors]).all():
                confirmation[j]=(raw[neighbors,0]>0).mean()
        pos=(ret[-21:]>0).sum(axis=0)/np.maximum(1,good[-21:].sum(axis=0))
        positive_vol=raw[:,3][raw[:,3]>0]
        floor=max(np.median(positive_vol)*1e-6,1e-12)
        denom=np.maximum(raw[:,3],floor)
        norm=(rankdata(raw[:,:2]/denom[:,None],axis=0)-.5)/len(keep)-.5
        cond=(raw[:,1]>0).mean()
        median_vol=np.median(raw[:,3])
        all_extra[t,keep]=np.column_stack([norm,pos,confirmation,np.full(len(keep),cond),np.full(len(keep),median_vol)])
    np.savez_compressed(OUT/"FEATURE_EXTRA.npz",extra=all_extra,dates=panel["dates"],families=panel["families"])


def design(panel):
    with np.load(OUT/"FEATURE_EXTRA.npz") as s:
        np.testing.assert_array_equal(s["dates"],panel["dates"])
        np.testing.assert_array_equal(s["families"],panel["families"])
        ext=s["extra"].astype(float)
    base=panel["x"][:,:,:5].astype(float)
    # No usable neighbors implies neutral confirmation. Report those cases for every cohort.
    missing=np.isnan(ext[:,:,3]) & (panel["representative"]>=0)
    ext[:,:,3]=np.where(missing,.5,ext[:,:,3])
    return np.concatenate([base,ext,base*(ext[:,:,4:5]-.5)],axis=2),missing


def fit(xs,targets,mature):
    blocks=[];ys=[];weights=[]
    for i in mature:
        good=np.isfinite(targets[i]) & np.isfinite(xs[i]).all(axis=1)
        blocks.append(xs[i,good])
        ys.append(targets[i,good]>=.75)
        weights.append(np.full(good.sum(),1/(len(mature)*good.sum())))
    x=np.vstack(blocks);y=np.concatenate(ys);w=np.concatenate(weights)
    logit=LogisticRegression(C=100,solver="lbfgs",max_iter=300,tol=1e-9)
    logit.fit(x,y,sample_weight=w)
    boost=HistGradientBoostingClassifier(max_leaf_nodes=7,max_iter=60,learning_rate=.06,min_samples_leaf=150,
                    l2_regularization=5,early_stopping=False,random_state=6801)
    boost.fit(x,y,sample_weight=w*len(w))
    return logit,boost


def percentiles(panel):
    rep=panel["representative"]
    ys=panel["y"]
    result=np.full_like(ys,np.nan)
    for i in range(len(rep)):
        for lag in (0,1):
            good=(rep[i]>=0)&np.isfinite(ys[i,:,lag])
            result[i,good,lag]=(rankdata(ys[i,good,lag])-.5)/good.sum()
    return result


def run(price_path=None):
    p=load_panel()
    if price_path:
        make_extras(p,price_path)
    x,missing=design(p)
    dates,ends,known=[pd.DatetimeIndex(p[k]) for k in ("dates","end","known")]
    pct=percentiles(p)
    with np.load(PARENT/"u67/results/CLUSTER.npz") as s:
        np.testing.assert_array_equal(s["families"],p["families"])
        memberships=dict(zip(s["dates"],s["labels"],strict=True))
    baseline=pd.read_csv(PARENT/"u67/results/SELEZIONI.csv").query("modello=='BASE'").set_index("data")
    fits=pd.read_csv(PARENT/"u66/results/FIT_CURVA.csv",float_precision="round_trip").query("modello=='BASE'").set_index("data")
    freeze=known[dates.get_loc("2026-07-01")]
    decisions=[];oracle=[];calibration=[];audit=[];coefs=[];cache={}
    for i,date in enumerate(dates):
        cutoff=min(known[i],freeze)
        used=np.flatnonzero(ends<cutoff)
        if len(used)<24:
            continue
        stamp=str(date.date()); rep=p["representative"][i]; active=np.flatnonzero(rep>=0)
        cl=memberships[stamp]; fam=p["families"]
        assert len(set(rep[active]))==len(active) and (cl[active]>=0).all()
        assert np.isfinite(x[i,active]).all()
        if cutoff not in cache:
            cache.clear()
            cache[cutoff]=fit(x,pct[:,:,0],used)
        logit,boost=cache[cutoff]
        probabilities=np.full(len(rep),np.nan)
        probabilities[active]=(logit.predict_proba(x[i,active])[:,1]+boost.predict_proba(x[i,active])[:,1])/2
        w=fits.loc[stamp,[f"w{j}" for j in range(5)]].to_numpy(dtype=float)
        bs=x[i,:,:5]@w
        assert ends[used[-1]]<cutoff<=known[i]<date
        coefs.append(dict(data=stamp,**dict(zip(FEATURES,logit.coef_[0],strict=True))))
        audit.append(dict(data=stamp,segnale=known[i],ultimo_esito=ends[used[-1]],mesi_fit=len(used),
                    famiglie=len(active),vicini_non_disponibili=int(missing[i].sum()),p_massima=probabilities[active].max()))
        for model,score in (("BASE",bs),("PROB",probabilities-.25)):
            order=active[np.lexsort((fam[active],-score[active]))]
            pair,reason=scegli_coppia(order,score,cl)
            if model=="BASE":
                expected=baseline.loc[stamp]
                assert tuple(p["isin"][rep[list(pair)]])==(expected.A,expected.B)
                # Retrospective best possible pair in each shortlist, on known outcomes only.
                # If labels are missing, explicitly provide pessimistic and optimistic bounds.
                for k in (2,5,10,20,50):
                    short=order[:k]
                    labels=pct[i,short,0]
                    vals=[]
                    for assume_win in (False,True):
                        wins=np.where(np.isfinite(labels),labels>=.75,assume_win)
                        win_groups=set(cl[short[wins]])
                        if len(set(cl[short]))<2:
                            vals.append(np.nan)
                        else:
                            vals.append(min(2,len(win_groups)))
                    oracle.append(dict(data=stamp,k=k,quanti_cluster=len(set(cl[short])),
                                       ignoti=int(np.isnan(labels).sum()),max_certi=vals[0],max_possibili=vals[1]))
            if pair:
                a,b=pair
                assert cl[a]!=cl[b]
            for lag in (0,1):
                ix=list(pair)
                realized=pct[i,ix,lag]
                full=bool(pair) and np.isfinite(realized).all()
                decisions.append(dict(data=stamp,fine=str(ends[i].date()),modello=model,ritardo=lag,investito=bool(pair),
                     causa=reason,completo=full,A=p["isin"][rep[a]] if pair else "",B=p["isin"][rep[b]] if pair else "",
                     cluster_A=cl[a] if pair else np.nan,cluster_B=cl[b] if pair else np.nan,
                     p_A=probabilities[a] if pair else np.nan,p_B=probabilities[b] if pair else np.nan,
                     conferma_A=x[i,a,8] if pair else np.nan,conferma_B=x[i,b,8] if pair else np.nan,
                     ampiezza=x[i,active[0],9],pct_A=realized[0] if pair else np.nan,pct_B=realized[1] if pair else np.nan,
                     hit=int(sum(realized>=.75)) if full else np.nan,peggiori=int(sum(realized<.25)) if full else np.nan))
        labels=pct[i,active,0]
        bins=np.minimum(9,(10*probabilities[active]).astype(int))
        for band in np.unique(bins):
            mask=(bins==band)&np.isfinite(labels)
            if mask.any():
                pr=probabilities[active][mask]; y=(labels[mask]>=.75).astype(float)
                calibration.append(dict(data=stamp,decile=int(band),n=len(y),somma_p=pr.sum(),successi=y.sum(),
                             somma_brier=((pr-y)**2).sum(),brier_025=((.25-y)**2).sum()))
    for name,obj in [("PREVISIONI",decisions),("ORACOLO",oracle),("CALIBRAZIONE",calibration),
                     ("FIT",audit),("COEFFICIENTI_LOGIT",coefs)]:
        pd.DataFrame(obj).to_csv(OUT/(name+".csv"),index=False,float_format="%.12g")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--prezzi",type=Path)
    run(cli.parse_args().prezzi)
