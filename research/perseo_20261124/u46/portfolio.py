"""Allocation and daily open accounting for the local-universe strategies."""

from dataclasses import dataclass

import numpy as np

from forecast import order, utility


@dataclass(frozen=True)
class Rule:
    source: str
    size: int
    cluster_veto: bool = False
    defense: bool = False


RULES = {
    "TREND_2_ASSOLUTO":Rule("ABS",2),
    "TREND_2_EQ":Rule("EQ",2),
    "TREND_2_BIL":Rule("BALANCED",2),
    "PRED_2_COMUNE":Rule("COMMON",2),
    "PRED_2":Rule("IND",2),
    "PRED_4":Rule("IND",4),
    "PRED_ADATTIVO":Rule("IND",0),
    "PRED_ADATTIVO_VETO":Rule("IND",0,True),
    "TREND_ADATTIVO_VETO":Rule("BALANCED",0,True),
    "PRED_ADATTIVO_DIFESA":Rule("IND",0,False,True),
    "PRED_ADATTIVO_VETO_DIFESA":Rule("IND",0,True,True),
}


def select(frame,rule,pred):
    trend_col = {"ABS":0,"EQ":1,"BALANCED":2}.get(rule.source,2)
    learned = pred is not None and rule.source in ("COMMON","IND")
    score = utility(pred.common if rule.source=="COMMON" else pred.individual) if learned else frame.trend[:,trend_col]
    rank = order(frame,score)
    if rule.size:
        picked = rank[:rule.size]
    else:
        near = max(.0005,.5*np.median(np.abs(score-np.median(score))))
        beyond = rank[2:6]
        good = (score[beyond]>0.)&(score[beyond]>=score[rank[0]]-near)
        picked = np.r_[rank[:2],beyond[good]]
    if rule.cluster_veto and len(np.unique(frame.cluster[picked]))<2:
        alternative = rank[:12][(frame.cluster[rank[:12]]!=frame.cluster[picked[0]])&(score[rank[:12]]>0.)]
        if len(alternative):
            picked[-1] = alternative[0]
        else:
            return np.array([],dtype=int),np.array([],dtype=int),"VETO_CLUSTER",learned
    return frame.asset[picked],frame.cluster[picked],"NORMAL",learned


def weights(groups,gross,strict):
    if not len(groups) or strict and len(np.unique(groups))<2:
        return np.zeros(len(groups))
    w = np.full(len(groups),gross/len(groups))
    if strict:
        _, inverse, count = np.unique(groups,return_inverse=True,return_counts=True)
        w = np.minimum(w,.5*gross/count[inverse])
    return w


def plans(prices,universe,predictions,rule,start):
    result = {}
    audit = []
    for i,frame in enumerate(universe.frames):
        k = frame.day
        if k<start:
            continue
        if k>=len(prices.dates)-1:
            break
        end = universe.frames[i+1].day if i+1<len(universe.frames) else len(prices.dates)-1
        asset,groups,why,trained = select(frame,rule,predictions.get(k))
        chosen = asset
        chosen_group = groups
        prior_gross = 1.
        calls = range(k,end,5) if rule.defense else (k,)
        for j in calls:
            can_change = j==k
            gross = .5 if rule.defense and universe.defense[j] else 1.
            if rule.defense and len(asset):
                if j==k:
                    blocked = universe.shock[j,asset].copy()
                    old_blocked = np.zeros(len(asset),dtype=bool)
                else:
                    old_blocked = blocked.copy()
                    blocked &= ~universe.recovery[j,asset]
                    blocked |= universe.shock[j,asset]
                chosen,chosen_group = asset[~blocked],groups[~blocked]
                can_change |= not np.array_equal(blocked,old_blocked) or gross!=prior_gross
            prior_gross = gross
            if not can_change:
                continue
            result[j] = chosen.copy(),chosen_group.copy(),gross
            audit.append(dict(date=prices.dates[j],info_date=prices.dates[j-1],kind="MENSILE" if j==k else "DIFESA",
                requested=len(asset),eligible=len(chosen),clusters=len(np.unique(chosen_group)),gross=gross,
                reason=why if j==k else "DIFESA",trained=trained,assets="|".join(prices.names[chosen])))
    return result,audit


def execute(prices,universe,plan,start,rule,bps,lag,solve_budget):
    n = len(prices.names)
    days = len(prices.dates)
    units = np.zeros(n)
    cash = 10_000.
    rate = bps/10000.
    last = np.ones(n)
    values = np.empty(days-start)
    weight = np.zeros(n)
    exposure = np.zeros(days-start)
    count = np.zeros(days-start,dtype=int)
    cluster_load = np.zeros(days-start)
    group = np.arange(n)
    orders = []
    exclusions = []
    queued = False
    target = {}
    plans_at = {j+lag:p for j,p in plan.items() if j+lag<days-1}
    for k in range(start,days):
        c = prices.close[k-1]
        last = np.where(np.isfinite(c),c,last)
        opened = prices.open[k]
        valid = np.isfinite(opened)
        mark = np.where(valid,opened,last)
        last = mark
        old = units*mark
        nav = old.sum()+cash
        values[k-start] = nav/10_000.
        if k in universe.clusters:
            # Unclustered live positions each retain their own class.
            ids,category = universe.clusters[k]
            group = n+np.arange(n)
            group[ids] = category
        if k<days-1 and (k in plans_at or queued):
            decision = k in plans_at
            if decision:
                target = plans_at[k]
            asset,groups,gross = target
            available = valid[asset]
            blocked_assets = asset[~available]
            picked = asset[available]
            weight.fill(0.)
            # Missing opens may defer exits. Do not buy a nonexistent opening.
            frozen = old[~valid].sum()
            if frozen==0. or not rule.cluster_veto:
                weight[picked] = weights(groups[available],gross,rule.cluster_veto)
            if decision and (len(blocked_assets) or frozen>0.):
                exclusions.append(dict(date=prices.dates[k],missing=len(blocked_assets),frozen=frozen,
                    asset_names="|".join(prices.names[blocked_assets])))
            ids = np.flatnonzero(valid&((units>0)|(weight>0)))
            if len(ids):
                usable_equity = nav-frozen
                resized,cost,n_orders = solve_budget(usable_equity,old[ids],weight[ids],1.,rate)
                change = resized*weight[ids]-old[ids]
                active = abs(change)>max(1e-12,usable_equity*1e-10)
                assert active.sum()==n_orders
                realized_cost = n_orders+rate*abs(change[active]).sum()
                assert abs(cost-realized_cost)<max(1e-8,nav*1e-10)
                orders.extend(dict(date=prices.dates[k],asset=prices.names[i],signed_notional=v,
                                  cost=1+rate*abs(v)) for i,v in zip(ids[active],change[active]))
                cash -= change.sum()+cost
                units[ids] = resized*weight[ids]/mark[ids]
                after = (units*mark).sum()+cash
                assert cash>=-1e-7 and abs(after+cost-nav)<max(1e-8,nav*1e-10)
            queued = frozen>0.
        held = units>1e-12
        positions = units[held]*mark[held]
        equity = positions.sum()+cash
        count[k-start] = held.sum()
        exposure[k-start] = positions.sum()/equity
        if len(positions):
            if k in plans_at:
                asset,groups,gross = plans_at[k]
                group[asset] = groups
            cluster_load[k-start] = np.bincount(group[held],weights=positions).max()/equity
            if rule.cluster_veto and k<days-1 and k in plans_at and not queued:
                assert len(np.unique(group[held]))>=2
                assert cluster_load[k-start]<=.5*plans_at[k][2]+1e-8
    return values,exposure,count,cluster_load,orders,exclusions
