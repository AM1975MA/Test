"""Walk-forward forecasts of relative returns and mutually exclusive ETF outcomes."""

from dataclasses import dataclass

import numpy as np
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge
from sklearn.metrics import roc_auc_score


STATES = ("crollo","rimbalzo","crescita","stagnazione")


@dataclass(frozen=True)
class Prediction:
    common: np.ndarray
    individual: np.ndarray
    prior: np.ndarray
    rebound_prior: float


def actual(price,index,frame):
    k = frame.day
    if k+21>=len(price.dates):
        return None
    opens = price.open[k:k+22,frame.asset]
    with np.errstate(invalid="ignore",divide="ignore"):
        returns = opens/opens[0]-1.
        a = np.log1p(returns[[5,21]])-np.log(index[[k+5,k+21]]/index[k])[:,None]
    t = returns[-1]
    terminal = np.isfinite(a).all(axis=0)&(np.isfinite(opens).sum(axis=0)>=18)
    loss = np.min(np.where(np.isfinite(returns),returns,0.),axis=0)<-np.maximum(.06,1.25*frame.vol21)
    gain = t>np.maximum(.025,.5*frame.vol21)
    bounce = gain&(frame.drawdown<=-.06)
    cls = np.where(bounce,1,np.where(loss,0,np.where(gain,2,3)))
    y = np.column_stack([a.T,np.eye(4)[cls]])
    y[~terminal] = np.nan
    return y


def calibrate(y,prior):
    prob = np.clip(y[:,2:],.01,.97)
    prob /= prob.sum(1,keepdims=True)
    # A small historical prior prevents tiny samples from implying certainty.
    y[:,2:] = .9*prob+.1*prior
    return y


def build(prices,universe):
    label = {f.day:actual(prices,universe.broad_open,f) for f in universe.frames}
    archive = []
    output = {}
    audit = []
    for frame in universe.frames:
        mature = [p for p in archive if p.day+21<frame.day][-60:]
        if len(mature)>=24:
            valid = [np.isfinite(label[p.day]).all(1) for p in mature]
            x = np.concatenate([p.x[ok] for p,ok in zip(mature,valid)])
            y = np.concatenate([label[p.day][ok] for p,ok in zip(mature,valid)])
            ids = np.concatenate([p.asset[ok] for p,ok in zip(mature,valid)])
            w = np.concatenate([np.full(ok.sum(),1./ok.sum()) for ok in valid])
            assert np.isclose(w.sum(),len(mature))
            mu = np.average(x,axis=0,weights=w)
            sd = np.sqrt(np.average((x-mu)**2,axis=0,weights=w)).clip(.05)
            xz = (x-mu)/sd
            target = y.copy()
            target[:,:2] = np.clip(target[:,:2],-.35,.35)
            fit = Ridge(alpha=4.,solver="cholesky").fit(xz,target,sample_weight=w)
            prior = np.average(y[:,2:],axis=0,weights=w)
            stressed = np.concatenate([p.drawdown[ok]<=-.06 for p,ok in zip(mature,valid)])
            rebound_prior = np.average(y[stressed,3],weights=w[stressed]) if stressed.any() else prior[1]
            collective = fit.predict((frame.x-mu)/sd)
            residual = target-fit.predict(xz)
            size = len(prices.names)
            n = np.bincount(ids,minlength=size)
            offset = np.column_stack([np.bincount(ids,weights=r,minlength=size)/(n+24.) for r in residual.T])
            # To damp ticker-specific sampling noise, use the common fit for event probabilities.
            by_asset = collective.copy()
            by_asset[:,:2] += offset[frame.asset,:2]
            output[frame.day] = Prediction(calibrate(collective,prior),calibrate(by_asset,prior),prior,rebound_prior)
            audit.append(dict(date=prices.dates[frame.day],training_months=len(mature),rows=len(y),
                last_maturity=prices.dates[mature[-1].day+21],individual_min=int(n[frame.asset].min()),
                individual_median=np.median(n[frame.asset])))
        if label[frame.day] is not None and np.isfinite(label[frame.day]).all(1).sum()>=8:
            archive.append(frame)
    return output,label,audit


def utility(pred):
    return .30*pred[:,0]+.70*pred[:,1]-.025*pred[:,2]+.0125*pred[:,3]


def order(frame,score):
    # The frame is already sorted by return-history signature. Resolve equal
    # forecasts by observed feature values, including volatility and recovery.
    keys = tuple(frame.x[:,j] for j in range(frame.x.shape[1]))
    return np.lexsort((*keys,-score))


def grade(prices,universe,predictions,labels,start):
    rows = []
    chosen = []
    for frame in universe.frames:
        k = frame.day
        if k<start or k not in predictions or labels[k] is None:
            continue
        y = labels[k]
        ok = np.isfinite(y).all(1)
        p = predictions[k]
        forecast = {"TREND":None,"PRED_COMUNE":p.common,"PRED_INDIVIDUALE":p.individual}
        if ok.sum()<8:
            continue
        for name,values in forecast.items():
            scores = frame.trend[:,2] if values is None else utility(values)
            first = order(frame,scores)[:2]
            ret = y[first,1]
            # Top2 are chosen before observing whether the target quote will exist.
            out = dict(date=prices.dates[k],maturity=prices.dates[k+21],model=name,observations=int(ok.sum()),
                coverage_top2=int(np.isfinite(ret).sum()),edge_top2=np.mean(ret) if np.isfinite(ret).all() else np.nan,
                edge_oracle_top2=np.sort(y[ok,1])[-2:].mean(),median_edge=np.median(y[ok,1]),
                rank_ic=spearmanr(scores[ok],y[ok,1]).statistic)
            for rank,j in enumerate(first,1):
                chosen.append(dict(date=prices.dates[k],model=name,rank=rank,asset=prices.names[frame.asset[j]],
                    proposed_score=scores[j],edge5=y[j,0],edge21=y[j,1],outcome=STATES[np.argmax(y[j,2:])] if ok[j] else None))
            if values is not None:
                for j,state in enumerate(STATES,2):
                    outcome = y[ok,j]
                    guess = values[ok,j]
                    out[f"brier_{state}"] = np.mean((guess-outcome)**2)
                    out[f"prior_{state}"] = np.mean((p.prior[j-2]-outcome)**2)
                    out[f"auc_{state}"] = roc_auc_score(outcome,guess) if np.unique(outcome).size>1 else np.nan
                stressed = ok&(frame.drawdown<=-.06)
                out["n_stressed"] = int(stressed.sum())
                if stressed.any():
                    rebound = y[stressed,3]
                    probability = values[stressed,3]
                    out["brier_rimbalzo_condizionale"] = np.mean((probability-rebound)**2)
                    out["prior_rimbalzo_condizionale"] = np.mean((p.rebound_prior-rebound)**2)
                    if np.unique(rebound).size>1:
                        out["auc_rimbalzo_condizionale"] = roc_auc_score(rebound,probability)
                        out["auc_solo_drawdown"] = roc_auc_score(rebound,-frame.drawdown[stressed])
            rows.append(out)
    return rows,chosen
