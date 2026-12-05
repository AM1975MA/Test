"""Estimate the incremental value of exchanging one of the K picks for a nearby challenger."""
import argparse
from collections import deque
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment, nnls

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT/"u105"))
from ranking import strength
from tenuta import END, PREFIX, History, rank, strata_for, trajectory, winners
from riaddestra import Ridge, frame, local_data, simulate, weekly

MODELS = ["U103","U105","solo_vincitori","U106","U106_60m"]


class PairFit:
    def __init__(self):
        self.gram = np.zeros((2,2))
        self.rhs = np.zeros((2,2))
        self.months = 0

    def add(self, x, response):
        if not len(x):
            return
        self.gram += x.T@x/len(x)
        self.rhs += x.T@response/len(x)
        self.months += 1

    def coefficients(self):
        if self.months < 12:
            return np.zeros((2,2))
        # Nonnegative ridge from the two-dimensional monthly sufficient statistics.
        chol = np.linalg.cholesky(self.gram + .10*self.months*np.eye(2))
        targets = np.linalg.solve(chol,self.rhs)
        return np.column_stack([nnls(chol.T, col)[0] for col in targets.T])


def make_pairs(base, strength_value, usable, names):
    order = np.lexsort((np.asarray(names), -base))
    k = (len(base)+9)//10
    shortlist = order[:2*k]
    inside, outside = order[:k], order[k:2*k]
    a, b = np.where(usable[inside,None] & usable[outside][None,:])
    incumbent, challenger = inside[a], outside[b]
    sd = np.std(base[shortlist])
    dbase = (base[challenger]-base[incumbent])/sd if sd>0 else np.zeros(len(a))
    x = np.column_stack([dbase,strength_value[challenger]-strength_value[incumbent]])
    return inside,outside,a,b,incumbent,challenger,x


def matching(inside,outside,a,b,top,keep):
    n = len(inside)
    gain = np.zeros((n,len(outside)+n))
    gain[a[keep],b[keep]] = top[keep]
    i,j = linear_sum_assignment(gain,maximize=True)
    flips = gain[i,j] > 0
    before, after = inside[i[flips]],outside[j[flips]]
    chosen = np.setdiff1d(inside,before)
    return np.concatenate([chosen,after]),before,after


def run_period(m,cache,dest,cut):
    dest.mkdir(exist_ok=True,parents=True)
    h = History(m,cache,cut)
    vals = trajectory(h)
    history = weekly(h,m,dest)
    roster = frame(m,cache,cut)
    ridge, scalar, paired = Ridge(5), Ridge(1), PairFit()
    recent = deque()
    todo = deque()
    monthly, orders, logpairs, history_audit, prefix_rows = [],[],[],[],[]
    for day,g in roster.groupby("date",sort=True):
        while todo and todo[0][0]<day:
            end,origin,old,s,old_base,old_pairs,y,mature = todo.popleft()
            if np.isfinite(y).sum()<8:
                continue
            label = winners(y)
            w = np.ones(len(y))
            ridge.add(old,label,w)
            if mature:
                scalar.add(s[:,None],label-old_base,w)
                ii,jj,diff = old_pairs
                known = np.isfinite(y[ii]) & np.isfinite(y[jj])
                resp = np.column_stack((label[jj]-label[ii], y[jj]-y[ii]))
                paired.add(diff[known],resp[known])
                if known.any():
                    snapshot = PairFit()
                    snapshot.add(diff[known],resp[known])
                    recent.append((origin,snapshot))
                valid = np.isfinite(y)
                history_audit.append(dict(origine=origin,maturazione=end,righe=valid.sum(),
                                          coppie=known.sum(),numeratore=np.mean((s*(label-old_base))[valid]),
                                          denominatore=np.mean(s[valid]**2)))
        t = h.dates.get_loc(day)-1
        ids = h.tickers.get_indexer(g.ticker)
        assert ids.min()>=0 and h.dates[t]<day and (g.known==h.dates[t]).all()
        features,mom,_ = local_data(h,t,ids,history[day][ids])
        x = features["neutra"]
        base = ridge.predict(x,np.column_stack([rank(v) for v in mom.T]).mean(axis=1))
        obs = vals[t,ids]
        s = strength(x,obs)
        group = strata_for(x)
        count = np.bincount(group[np.isfinite(obs)],minlength=9)
        usable = np.isfinite(obs) & (count[group]>=3)
        beta = max(0.,scalar.predict(np.ones((1,1)),np.zeros(1))[0])
        base105 = base + beta*s
        names = g.ticker.to_numpy()
        inside,outside,a,b,ii,jj,diff = make_pairs(base,s,usable,names)
        returns = g.ret.to_numpy()
        end = g.end.iloc[0]
        if day.year>=2020:
            cutoff = day - pd.DateOffset(years=5)
            while recent and recent[0][0]<cutoff:
                recent.popleft()
            window = PairFit()
            for _,snapshot in recent:
                window.gram += snapshot.gram
                window.rhs += snapshot.rhs
                window.months += snapshot.months
            rank105 = np.lexsort((names,-base105))[:len(inside)]
            variants = {"U103":inside,"U105":rank105}
            weights = {}
            flags = {}
            for fit,models in [(paired,["solo_vincitori","U106"]),(window,["U106_60m"])]:
                coef = fit.coefficients()
                top,gross = (diff@coef).T
                improved = (diff[:,1]>0)&(top>1e-12)
                above_cost = improved & (gross>.003)
                for model in models:
                    qualify = improved if model=="solo_vincitori" else above_cost
                    picks,dropped,added = matching(inside,outside,a,b,top,qualify)
                    variants[model] = picks
                    weights[model] = coef
                    flags[model] = (improved.sum(), above_cost.sum(), fit.months)
                    if len(dropped) and pd.notna(end):
                        lookup = {(u,v):l for l,(u,v) in enumerate(zip(ii,jj))}
                        for u,v in zip(dropped,added):
                            q=lookup[(u,v)]
                            logpairs.append(dict(origine=day,modello=model,esce=names[u],entra=names[v],
                                                 delta_top_prev=top[q],delta_lordo_prev=gross[q],forza_esce=s[u],
                                                 forza_entra=s[v],r_esce=returns[u],r_entra=returns[v]))
            hi,lo = winners(returns),winners(-returns)
            for model,picks in variants.items():
                coef=weights.get(model,weights["U106"])
                admissible,net,training_months=flags.get(model,flags["U106"])
                k=len(inside)
                assert len(np.unique(picks))==k
                orders.append(pd.DataFrame(dict(origine=day,ticker=names[picks],modello=model,scelta="decile",peso=1/k)))
                if pd.notna(end):
                    added,removed=np.setdiff1d(picks,inside),np.setdiff1d(inside,picks)
                    monthly.append(dict(origine=day,fine=end,modello=model,k=k,swaps=len(added),
                          top=np.nansum(hi[picks]),bottom=np.nansum(lo[picks]),quota=np.nansum(hi[picks])/np.nansum(hi),
                          quota_bottom=np.nansum(lo[picks])/np.nansum(lo),top_entrati=np.nansum(hi[added]),
                          top_usciti=np.nansum(hi[removed]),bottom_entrati=np.nansum(lo[added]),bottom_usciti=np.nansum(lo[removed]),
                          coppie=len(diff),ammissibili_top=admissible,ammissibili_nette=net,mesi_fit=training_months,
                          base_top=coef[0,0],tenuta_top=coef[1,0],base_profitto=coef[0,1],tenuta_profitto=coef[1,1],beta_u105=beta))
            coef,limited=weights["U106"],weights["U106_60m"]
            prefix_rows.append(pd.DataFrame(dict(origine=day,ticker=names,U103=base,U105=base105,tenuta=s,usabile=usable,
                                                 U106=np.isin(np.arange(len(base)),variants["U106"]),
                                                 U106_60m=np.isin(np.arange(len(base)),variants["U106_60m"]),
                                                 base_top_60=limited[0,0],tenuta_top_60=limited[1,0],
                                                 base_lordo_60=limited[0,1],tenuta_lordo_60=limited[1,1],
                                                 solo_vincitori=np.isin(np.arange(len(base)),variants["solo_vincitori"]),
                                                 base_top=coef[0,0],tenuta_top=coef[1,0],base_lordo=coef[0,1],tenuta_lordo=coef[1,1])))
        if pd.notna(end):
            todo.append((end,day,x,s,base,(ii,jj,diff),returns,ridge.n>=12))
    return h,pd.concat(orders),pd.DataFrame(monthly),pd.DataFrame(logpairs),pd.DataFrame(history_audit),pd.concat(prefix_rows,ignore_index=True)


def run(m,cache,work,out):
    dest=work/m
    hist,orders,monthly,logpairs,audit,pred=run_period(m,cache,dest,END)
    base=pd.read_pickle(dest/'u105.pkl').sort_values(['origine','ticker']).reset_index(drop=True)
    p=pred.sort_values(['origine','ticker']).reset_index(drop=True)
    pd.testing.assert_frame_equal(p[['origine','ticker']],base[['origine','ticker']])
    np.testing.assert_array_equal(p[['U103','U105']].values,base[['U103','U105']].values)
    orders.to_csv(dest/"scelte.csv.gz",index=False,float_format="%.15g")
    with np.load(cache/(m+".npz")) as f:
        opening=f["open"][:len(hist.dates)]
    simulate(hist,opening,m,dest)
    op=pd.read_csv(dest/"aperture.csv.gz",parse_dates=["data"]).rename(columns={"data":"origine"})
    op["netto"]=op.groupby('modello').apertura.shift(-1)/op.apertura-1
    monthly=monthly.merge(op[["origine","modello","netto"]],on=["origine","modello"],validate="one_to_one")
    assert len(monthly)==82*len(MODELS) and monthly.netto.notna().all()
    archived=pd.read_csv(PROJECT/f"u105/risultati/mesi_{m}.csv",parse_dates=["origine","fine"])
    cols=["origine","fine","modello"]
    ref=monthly[monthly.modello.isin(["U103","U105"])].sort_values(cols)
    archived=archived.sort_values(cols)
    np.testing.assert_array_equal(ref[cols].values,archived[cols].values)
    np.testing.assert_allclose(ref[['quota','quota_bottom','netto']],archived[['quota','quota_bottom','netto']],rtol=1e-11,atol=2e-12)
    sub=dest/"taglio"
    sub.mkdir(exist_ok=True)
    with np.load(cache/(m+".npz")) as f:
        take=pd.DatetimeIndex(f["dates"])<=PREFIX
        np.savez_compressed(sub/(m+".npz"),**{k:f[k] if k=="names" else f[k][take] for k in f.files})
    *_,short=run_period(m,sub,dest/"prefisso",PREFIX)
    pd.testing.assert_frame_equal(pred[pred.origine<=PREFIX].reset_index(drop=True),short,check_exact=True)
    monthly.to_csv(out/f"mesi_{m}.csv",index=False,float_format="%.15g")
    logcols=["origine","modello","esce","entra","delta_top_prev","delta_lordo_prev","forza_esce","forza_entra","r_esce","r_entra"]
    logpairs.reindex(columns=logcols).to_csv(out/f"scambi_{m}.csv",index=False,float_format="%.12g")
    audit.to_csv(out/f"storico_{m}.csv",index=False,float_format="%.12g")
    print(m,len(pred),"punteggi",len(short),"al taglio",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("market",choices=["EU","USA","TR"])
    for f in ["cache","work","out"]:
        p.add_argument(f,type=Path)
    a=p.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",RuntimeWarning)
        run(a.market,a.cache,a.work,a.out)
