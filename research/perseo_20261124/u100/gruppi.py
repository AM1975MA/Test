"""Nested walk-forward group models on the same historical U94 monthly roster."""
from collections import deque
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata

from rischio import dispersion
from storia import Storia

LOCAL = ["senza_rischio", "rms", "centrata", "neutra"]
JOINT = ["gruppo", "interno", "placebo", "specifico"]


def zscore(v):
    v = np.asarray(v, dtype=float)
    good = np.isfinite(v)
    out = np.zeros_like(v)
    if good.any():
        mean, sd = v[good].mean(), v[good].std()
        if sd > 1e-12:
            out[good] = (v[good]-mean)/sd
    return out


def rank(v):
    v = np.asarray(v)
    ok = np.isfinite(v)
    result = np.zeros(len(v))
    if ok.any():
        result[ok] = (rankdata(v[ok])-.5)/ok.sum()-.5
    return result


class Ridge:
    """Each mature month contributes one equal-weight least-squares cross-product."""
    def __init__(self, k):
        self.gram = np.zeros((k,k))
        self.rhs = np.zeros(k)
        self.n = 0

    def add(self, x, y, w):
        ok = np.isfinite(y) & (w>0)
        if ok.sum() < 3:
            return
        a, b = x[ok], y[ok]
        weight = w[ok]/w[ok].sum()
        self.gram += a.T @ (weight[:,None]*a)
        self.rhs += a.T @ (weight*b)
        self.n += 1

    def predict(self,x,fallback):
        if self.n < 12:
            return fallback.copy()
        beta = np.linalg.solve(self.gram + .10*self.n*np.eye(len(self.rhs)), self.rhs)
        return x@beta


def group_data(cluster, momentum):
    first, second = momentum[:,0], momentum[:,1]
    ctx = np.zeros((len(cluster),3))
    rel = np.zeros((len(cluster),2))
    good = np.zeros(len(cluster),bool)
    for c in np.unique(cluster):
        idx = np.flatnonzero(cluster == c)
        if len(idx)<3:
            continue
        f, s = first[idx], second[idx]
        complete = np.isfinite(f) & np.isfinite(s)
        ids = idx[complete]
        if len(ids)<3:
            continue
        good[ids] = True
        src = np.column_stack([first[ids],second[ids],first[ids]>0])
        ctx[ids] = (src.sum(axis=0)-src)/(len(ids)-1)
        rel[ids] = np.column_stack([rank(first[ids]),rank(second[ids])])*np.sqrt(12)
    if good.any():
        for k in range(ctx.shape[1]):
            ctx[good,k] = zscore(ctx[good,k])
    return ctx,rel,good


def local_data(hist, t, ids, u98):
    h = hist.log
    momentum = np.column_stack([h[t,ids]-h[t-k,ids] for k in (21,63,126)])
    returns = np.diff(h[t-63:t+1,ids],axis=0)
    near = dispersion(returns[-21:], True)
    far = dispersion(returns, True)
    risk = [np.log(np.sqrt(a*b)) for a,b in zip(near,far)]
    m = np.column_stack([zscore(rank(x)) for x in momentum.T])
    basis = np.column_stack([np.ones(len(ids)),m,m*m])
    raw, clean = map(zscore,risk)
    residual = clean-basis@np.linalg.lstsq(basis,clean,rcond=None)[0]
    neutral = zscore(residual)
    assert np.max(abs(basis.T@neutral))/len(ids) < 1e-8
    fixed = np.column_stack([zscore(rank(u98)),m])
    if len(ids)>3:
        order=np.argsort(m[:,1],kind="stable")
        top=order[-max(1,len(ids)//5):]
    else:
        top=np.arange(len(ids))
    audit = [np.mean(raw*m[:,1]),np.mean(clean*m[:,1]),np.mean(neutral*m[:,1]),
             np.mean(raw[top]),np.mean(clean[top]),np.mean(neutral[top])]
    return {"senza_rischio":fixed,"rms":np.column_stack([fixed,raw]),
            "centrata":np.column_stack([fixed,clean]),"neutra":np.column_stack([fixed,neutral])}, momentum, audit


def inside_targets(y,eligible,cluster):
    centered=np.full(len(y),np.nan)
    w=np.zeros(len(y))
    for c in np.unique(cluster[eligible]):
        ids=np.flatnonzero((cluster==c)&eligible&np.isfinite(y))
        if len(ids)>=3:
            centered[ids]=y[ids]-np.mean(y[ids])
            w[ids]=1/len(ids)
    return centered,w


def choose(score, cluster, names, fixed=None):
    levels=np.unique(cluster)
    means=np.array([np.mean(score[cluster==c]) for c in levels])
    # Canonical ticker breaks ties and keeps the selected set reproducible.
    label=np.array([min(names[cluster==c]) for c in levels])
    selected=levels[np.lexsort((label,-means))[:max(1,int(np.ceil(len(levels)*.20)))]] if fixed is None else fixed
    winners=[]
    for c in selected:
        ids=np.flatnonzero(cluster==c)
        winners.append(ids[np.lexsort((names[ids],-score[ids]))[0]])
    return selected, np.array(winners)


def run(hist, roster, u98, out):
    fits={k:Ridge(4 if k=="senza_rischio" else 5) for k in LOCAL}
    groupfits={k:(Ridge(3),Ridge(2)) for k in ("reale","casuale")}
    history=Storia()
    queue=deque()
    predictions=[];selected=[];hashes=[];exposure=[]
    for day, frame in roster.groupby("date",sort=True):
        while queue and queue[0][0]<day:
            end, x, labels, aux, families, general = queue.popleft()
            if np.isfinite(labels).sum()<8:
                continue
            actual=rank(labels)
            actual[~np.isfinite(labels)]=np.nan
            w=np.ones(len(actual))
            for k,model in fits.items():
                model.add(x[k],actual,w)
            for k,(ctx,rel,good,c,p0,p1) in aux.items():
                cm,im=groupfits[k]
                cm.add(ctx,actual-p0,good.astype(float))
                target,weight=inside_targets(actual-p1,good,c)
                im.add(rel,target,weight)
            ctx,rel,good,c,p0,p1=aux["reale"]
            history.add(families,c,good,rel,actual-general)
        names=frame.ticker.to_numpy()
        ids=hist.tickers.get_indexer(names)
        assert np.all(ids>=0) and frame.family.is_unique
        t=hist.dates.get_loc(day)-1
        data,mom,audit=local_data(hist,t,ids,u98[day][ids])
        fallback=np.mean(np.column_stack([rank(m) for m in mom.T]),axis=1)
        pred={k:fit.predict(data[k],fallback) for k,fit in fits.items()}
        real=frame.cluster.to_numpy()
        seed=int(day.strftime("%Y%m%d"))
        aux={}
        for group,clusters in [("reale",real),("casuale",np.random.default_rng(seed).permutation(real))]:
            ctx,rel,good=group_data(clusters,mom)
            cm,im=groupfits[group]
            p0=pred["neutra"]
            p1=p0+cm.predict(ctx,np.zeros(len(ctx)))*good
            p2=p1+im.predict(rel,np.zeros(len(rel)))*good
            if group=="reale":
                pred["gruppo"],pred["interno"]=p1,p2
                coverage=good.sum()
            else:
                pred["placebo"]=p2
            aux[group]=(ctx,rel,good,clusters,p0,p1)
        _,rel,good,_,_,_=aux["reale"]
        families=frame.family.to_numpy()
        correction,memory=history.predict(families,real,good,rel)
        pred["specifico"]=pred["interno"]+correction
        end=frame.end.iloc[0]
        if pd.notna(end):
            queue.append((end,data,frame.ret.to_numpy(),aux,families,pred["interno"]))
        if day.year<2020:
            continue
        exposure.append((day,len(real),len(np.unique(real)),coverage,fits["neutra"].n,np.count_nonzero(memory),*audit))
        rows=pd.DataFrame({"origine":day,"fine":end,"ticker":names,"cluster":real,
                           "esito":frame.ret.to_numpy(),**pred})
        predictions.append(rows)
        digest=hashlib.sha256()
        digest.update("\n".join(names).encode())
        digest.update(real.astype("<i4").tobytes())
        for score in pred.values():
            digest.update(score.round(12).astype("<f8").tobytes())
        hashes.append((day,len(real),digest.hexdigest()))
        fixed,_=choose(pred["neutra"],real,names)
        for k,score in pred.items():
            for kind,clusters in [("libera",None),("fissa",fixed)]:
                _,picked=choose(score,real,names,clusters)
                for i in picked:
                    selected.append((day,k,kind,names[i],real[i],1/len(picked)))
    pd.concat(predictions,ignore_index=True).to_csv(out/"ranking.csv.gz",index=False,float_format="%.12g")
    pd.DataFrame(selected,columns="origine modello scelta ticker cluster peso".split()).to_csv(out/"scelte.csv.gz",index=False,float_format="%.15g")
    pd.DataFrame(exposure,columns="origine famiglie cluster coperte mesi_fit famiglie_storia_specifica corr_rms corr_centrata corr_neutra top_rms top_centrata top_neutra".split()).to_csv(out/"esposizione.csv",index=False,float_format="%.12g")
    pd.DataFrame(hashes,columns=["origine","famiglie","sha256_12dec"]).to_csv(out/"impronte.csv",index=False)
