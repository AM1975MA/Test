"""Confronto previsionale locale con gruppi e analoghi, senza pesi o protezioni di portafoglio."""
import argparse
from pathlib import Path
from scipy.stats import rankdata
import numpy as np
import pandas as pd
from panieri import HERE, standard_market, trade_republic, group_peers, ranks, snapshot, scegli_coppia

START = pd.Timestamp("2024-01-01")
FREEZE = pd.Timestamp("2026-07-01")
END = pd.Timestamp("2026-11-01")
ARMS = ("BASE","ANALOGHI","GRUPPI")
OUT = HERE/"results"

def weekly(m):
    ends, states, labels, grams, gradients = [], [], [], [], []
    starts = np.array([s.entry for s in m.months])
    for entry in range(starts[0], len(m.dates)-21, 5):
        history = m.months[starts.searchsorted(entry, side="right")-1]
        ids, state, features = snapshot(m,history,entry-1)
        if state is None:
            continue
        rr = np.log(m.execution[entry+21,history.reps[ids]] / m.execution[entry,history.reps[ids]])
        pct = ranks(rr)
        valid = np.isfinite(pct)
        if valid.sum()<8:
            continue
        x = features[valid]
        x = x - x.mean(axis=0)
        targets = np.column_stack([pct[valid], pct[valid]>=.75])
        y = np.full(len(m.families), np.nan, dtype=np.float32)
        y[ids] = pct
        ends.append(m.dates[entry+21])
        states.append(state)
        labels.append(y)
        grams.append(x.T@x/len(x))
        gradients.append(x.T@(targets-targets.mean(axis=0))/len(x))
    return pd.DatetimeIndex(ends), np.array(states), np.array(labels), np.array(grams), np.array(gradients)

def analog_forecast(train_states, labels, state, ids, groups):
    scales = np.maximum(train_states.std(axis=0),1e-8)
    distance = (((train_states-state)/scales)**2).sum(axis=1)
    closest = np.argsort(distance,kind="stable")[:40]
    outcomes = labels[closest][:,ids]
    count = np.isfinite(outcomes).sum(axis=0)
    sums = np.column_stack([np.nansum(outcomes,axis=0), np.sum(outcomes>=.75,axis=0)])
    forecasts = np.empty_like(sums, dtype=float)
    for k,neutral in enumerate((.5,.25)):
        prior = (sums[:,k]+16*neutral)/(count+16)
        forecasts[:,k] = (sums[:,k]+16*group_peers(prior,groups))/(count+16)
    return forecasts

def ranking(native, pred, labels):
    overall = .5*(ranks(native)+ranks(pred[:,0]))-.5
    order = np.lexsort((labels,-overall))
    top = order[:12]
    refinement = ranks(overall[top]) + ranks(pred[top,1])
    refined = top[np.lexsort((np.arange(len(top)),-refinement))]
    # Assign the previous score levels to the revised order. Ties use the explicit order.
    score = overall.copy()
    score[refined] = overall[top]
    final = np.r_[refined,order[len(top):]]
    return ((order,overall), (final,score))

def evaluate(m, month, t, ids, ranksets, real, pack, rows):
    date = str(m.dates[month.entry].date())
    for lag,y in enumerate(real):
        known = np.isfinite(y)
        for label,(order,score) in ranksets.items():
            pair,reason = scegli_coppia(order,score,month.groups[ids])
            ii = np.array(pair,dtype=int)
            chosen = ids[ii]
            assert not len(pair) or (month.groups[chosen[0]]!=month.groups[chosen[1]] and len(set(month.reps[chosen]))==2)
            ordinals = np.empty(len(order),dtype=int)
            ordinals[order] = np.arange(1,len(order)+1)
            # Ordered ties in the final display are deterministic; for rank correlation score ties retain midpoint.
            signed = score
            good = known[ids]
            ic = np.corrcoef(ranks(signed[good]), ranks(y[ids][good]))[0,1] if good.sum()>2 else np.nan
            q = y[chosen]
            complete = len(ii)==2 and np.isfinite(q).all()
            returns = m.execution[month.end+lag,month.reps[chosen]]/m.execution[month.entry+lag,month.reps[chosen]]-1
            top = y[ids[order[:10]]]
            rows.append(dict(market=m.label,date=date,lag=lag,model=label,
                end=str(m.dates[month.end].date()),native_date=str(month.score_date.date()),assets=int((month.reps>=0).sum()),scored=len(ids),
                observed_population=int(known.sum()),observed_scored=int(good.sum()),active=len(pair)==2,
                complete=complete,reason=reason,A=m.names[month.reps[chosen[0]]] if len(ii) else '',
                B=m.names[month.reps[chosen[1]]] if len(ii) else '',cluster_A=month.groups[chosen[0]] if len(ii) else -1,
                cluster_B=month.groups[chosen[1]] if len(ii) else -1,hit=int(sum(q>=.75)) if complete else np.nan,
                ic=ic,hit10=np.sum(top>=.75)/np.isfinite(top).sum() if np.isfinite(top).any() else np.nan,
                obs10=np.isfinite(top).sum(),pct2=q.mean() if complete else np.nan,
                pair_return=returns.mean() if complete else np.nan))
            if lag==0:
                pack[label][t,ids] = ordinals
                pack["MID_"+label][t,ids] = np.rint(2*rankdata(score)).astype(np.int16)
        pack['pct'+str(lag)][t,known] = y[known]

def run(m, out, training, development=False):
    ends, states, labels, grams, gradients = training
    freeze = m.dates[next(s.entry for s in m.months if m.dates[s.entry]>=FREEZE)-1]
    if development:
        test = [s for s in m.months if m.dates[s.entry]<START and ends.searchsorted(m.dates[s.entry-1])>=104 and np.isfinite(s.native).sum()>=12]
    else:
        test = [s for s in m.months if START<=m.dates[s.entry]<END]
    shape = (len(test),len(m.families))
    methods = ["BASE","ANALOGHI_GEN","ANALOGHI_FIN","GRUPPI_GEN","GRUPPI_FIN"]
    pack = {key:np.zeros(shape,dtype=np.int16) for method in methods for key in (method,"MID_"+method)}
    for key in ('pct0','pct1'):
        pack[key] = np.full(shape,np.nan,dtype=np.float32)
    rows, audit = [], []
    for t,month in enumerate(test):
        k = month.entry-1
        cutoff = min(m.dates[k],freeze)
        n = ends.searchsorted(cutoff)
        assert n>=104 and ends[n-1]<cutoff and month.score_date < m.dates[month.entry]
        roster, state, features = snapshot(m,month,k)
        assert len(roster)==int((month.reps>=0).sum())
        eligible = np.isfinite(month.native[roster])
        ids = roster[eligible]
        assert len(ids)>=12
        native = month.native[ids]
        groups = month.groups[roster]
        predictions = analog_forecast(states[:n],labels[:n],state,roster,groups)
        weights = np.linalg.solve(grams[:n].mean(axis=0)+.02*np.eye(features.shape[1]), gradients[:n].mean(axis=0))
        fit = features@weights
        ranksets = {'BASE':(np.lexsort((m.families[ids],-native)),native)}
        for name,pred in (("ANALOGHI",predictions),("GRUPPI",fit)):
            first, final = ranking(native,pred[eligible],m.families[ids])
            ranksets[name+'_GEN']=first
            ranksets[name+'_FIN']=final
        realized=[]
        for lag in (0,1):
            values = np.full(len(m.families),np.nan)
            values[roster] = np.log(m.execution[month.end+lag,month.reps[roster]]/m.execution[month.entry+lag,month.reps[roster]])
            realized.append(ranks(values))
        evaluate(m,month,t,ids,ranksets,realized,pack,rows)
        audit.append(dict(market=m.label,date=m.dates[month.entry],asof=m.dates[k],cutoff=cutoff,
            newest_label=ends[n-1],weeks=n,families=len(roster),scored=len(ids),clusters=len(set(groups[groups>=0])),
            b21=state[0],b63=state[1],vol_ratio=state[2]))
    stored_dates=np.array([str(m.dates[s.entry].date()) for s in test])
    if development:
        return rows,audit
    np.savez_compressed(out/f"RANGHI_{m.label}.npz",families=m.families.astype(str),dates=stored_dates,
                        names=m.names.astype(str),reps=np.stack([s.reps for s in test]).astype(np.int16),
                        clusters=np.stack([s.groups for s in test]).astype(np.int16),**pack)
    return rows,audit

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--inputs",required=True,type=Path)
    p.add_argument("--tr-prezzi",required=True,type=Path)
    p.add_argument("--out",type=Path,default=OUT)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    records, checks, dev=[],[],[]
    for name in ('USA','EU','TR'):
        print(name,flush=True)
        market=trade_republic(args.tr_prezzi) if name=='TR' else standard_market(name,args.inputs)
        training=weekly(market)
        events,audit=run(market,args.out,training)
        records.extend(events);checks.extend(audit)
        earlier,_=run(market,args.out,training,development=True)
        dev.extend(earlier)
    pd.DataFrame(records).to_csv(args.out/'MESI.csv',index=False,float_format='%.12g')
    early=pd.DataFrame(dev)
    early[early.model.isin(('BASE','ANALOGHI_GEN','GRUPPI_GEN')) & early.lag.eq(0)].to_csv(args.out/'SVILUPPO_ESPERTI.csv',index=False,float_format='%.12g')
    pd.DataFrame(checks).to_csv(args.out/'FIT.csv',index=False,float_format='%.12g')
