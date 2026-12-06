"""Confronta due regole di scelta indipendenti nel conto nativo regionale Perseo."""
import argparse
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path[:0] = [str(PROJECT / s) for s in ('u93', 'u94', 'u91', 'u46')]
import market
from panel import frame
from bars import metadata
from applica import weight_signal
from omologhi import HOMOLOGUES
from policy import build_tapes
from run import simulate, metrics, save

CUT = pd.Timestamp('2024-06-14')
OUT = HERE / 'risultati'


def rotations(filename, name):
    return pd.read_csv(PROJECT/'u91/risultati'/filename, parse_dates=['date', 'known']).query(
        'market == @name').set_index('date').sort_index()


def pairs(name, cache, end):
    original = rotations('selezione_regionale.csv', name).loc[:end]
    donor = rotations('piani_rotazioni.csv', name).loc[:end]
    rosa = pd.read_csv(PROJECT/'u94/results/decisioni.csv.gz',parse_dates=['date']).query(
        "market==@name and method=='ROSA_SECONDA'").set_index('date')
    meta = metadata(name)
    with np.load(cache/(name+'.npz')) as bars:
        dates = pd.DatetimeIndex(bars['dates'])
        n = dates.searchsorted(end, side='right')
        dates = dates[:n]
        col = pd.Index(bars['names'])
        op, cl = (pd.DataFrame(bars[key][:n], index=dates, columns=col) for key in ('open', 'close'))
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)
        # Exclude all forward labels and endogenous fitted predictions from the signal.
        universe = frame(name, cache, end)[['date','known','ticker','family','cluster']]
    rosters = {d:g.copy() for d,g in universe.groupby('date')}
    decisions = []
    for day, base in original.iterrows():
        old = donor.loc[day]
        assert max(old.known,base.known) < day
        used = []
        # Prefer admissible inherited legs, then fill missing legs from the regional pair.
        for r in (old, base):
            for leg in ('a', 'b'):
                t = r[leg]
                cid = r['cluster_'+leg]
                if pd.isna(t) or pd.isna(cid) or cid<0:
                    continue
                fam = meta.at[t,'family']
                if all(t != other and cid != c and fam != f for other,c,f in used):
                    used.append((t,cid,fam))
                if len(used)==2:
                    break
            if len(used)==2:
                break
        candidates = {'EREDITA': [t for t,_,_ in used]}
        pool = rosters.get(day)
        fallback = rosa.loc[day,['a','b']].tolist()
        candidates['U94'] = fallback
        recovered = []
        if pool is not None:
            rows = pool.set_index('ticker')
            reps = pool.set_index('family').ticker
            def take(options):
                for t in options:
                    if t not in meta.index:
                        continue
                    family = meta.at[t,'family']
                    if family not in reps:
                        continue
                    t = reps.at[family]
                    cid = rows.at[t,'cluster']
                    if all(family!=f and cid!=c for _,f,c in recovered):
                        recovered.append((t,family,cid))
                        return
            # Reserve native admissible positions first; use only the crosswalk recorded in U91.
            old_legs = [t for t in [old.a_old,old.b_old] if pd.notna(t)]
            for t in old_legs:
                take([t])
            for t in old_legs:
                if len(recovered)<2 and t not in meta.index:
                    take(HOMOLOGUES[name].get(t,[]))
            for t in fallback:
                if len(recovered)<2:
                    take([t])
        candidates['OMOLOGHI'] = [t for t,_,_ in recovered] if len(recovered)==2 else fallback
        fresh = []
        k = dates.get_loc(day)
        if pool is not None and k>=253:
            assert pool.known.max() < day
            tick = pool.ticker
            # From 1y ago to 3m ago, and from 3m ago to last week. No overlapping returns.
            prior = cl.iloc[k-64][tick] / cl.iloc[k-253][tick]
            recent = cl.iloc[k-6][tick] / cl.iloc[k-64][tick]
            perf = pd.concat([prior.rank(pct=True),recent.rank(pct=True)],axis=1).dropna()
            pool = pool.set_index('ticker').join(perf.min(axis=1).rename('floor')).dropna(subset='floor')
            pool = pool.join(perf.mean(axis=1).rename('mean')).sort_values(['floor','mean'],ascending=False,kind='stable')
            if len(pool):
                leader = pool.iloc[0]
                other = pool[(pool.cluster != leader.cluster) & (pool.family != leader.family)]
                if len(other):
                    fresh = [leader.name,other.index[0]]
        candidates['FORZA_PERSISTENTE'] = fresh
        for rule, chosen in candidates.items():
            a,b = (chosen if len(chosen)==2 else (base.a,base.b))
            assert all(t in meta.index for t in (a,b) if pd.notna(t))
            decisions.append(dict(method=rule,date=day,a=a,b=b,known=base.known))
    result = {}
    decision_log = []
    for rule, choice in pd.DataFrame(decisions).groupby('method'):
        plan = original.copy()
        plan[['a','b']] = choice.set_index('date')[['a','b']]
        confirmed = market.reserve_confirm(name,plan)
        for i,(day,r) in enumerate(plan.iterrows()):
            original_pair = original.loc[day, ['a','b']]
            changed = not original_pair.equals(r[['a','b']])
            reserve_guard = False
            if changed and pd.notna(r.a):
                hist = np.log(cl[[r.a,r.b]].loc[cl.index<day].tail(64)).diff().dropna()
                if len(hist)>=45 and not confirmed[i] and pd.notna(r.trend_riserva):
                    reserve_guard = hist.iloc[:,0].corr(hist.iloc[:,1]) >= .8
                if reserve_guard:
                    plan.loc[day,['a','b']] = original_pair
                else:
                    wa,wb,n = weight_signal(op,cl,day,[r.a,r.b])
                    plan.loc[day,['quota_a_se_coppia','quota_b_se_coppia','osservazioni']] = [wa,wb,n]
            decision_log.append(dict(market=name,method=rule,date=day,known=r.known,
                a=plan.at[day,'a'],b=plan.at[day,'b'],base_a=original_pair.a,base_b=original_pair.b,
                reserve_guard=reserve_guard,weight_a=plan.at[day,'quota_a_se_coppia']))
        result[rule]=plan
    result['U93']=original
    return result,pd.DataFrame(decision_log)


def evaluate(name, cache, inputs):
    plans, audit = pairs(name,cache,market.LAST)
    prefix, _ = pairs(name,cache,CUT)
    us = market.macro(inputs,cache)
    module,engine = market.load_reentry(inputs)
    known_nav = pd.read_csv(PROJECT/'u93/results/nav_giornaliero_standard.csv.gz',parse_dates=['date']).query(
        'market==@name').set_index('date').CONTROLLO
    records=[]; monthly=[]; trades=[]; checks=[]
    for rule,plan in plans.items():
        key=['a','b','quota_a_se_coppia']
        pd.testing.assert_frame_equal(plan.loc[:CUT,key],prefix[rule][key])
        pack=market.prepare(name,cache,us,plans=plan)
        assert pack.reserve.target.eq(1).all()
        tapes,_=build_tapes(pack)
        for bps,lag in [(15,0),(30,0),(15,1)]:
            nav,orders,ledger=simulate(pack,tapes['CONTROLLO'],'CONTROLLO',bps,lag,0,module,engine)
            tags=dict(market=name,method=rule,bps=bps,lag=lag)
            if (bps,lag)==(15,0):
                if rule=='U94':
                    reference = pd.read_csv(PROJECT/'u94/results/nav_standard.csv.gz',parse_dates=['date']).query(
                        'market==@name').set_index('date').NATIVO_ROSA_SECONDA
                    np.testing.assert_allclose(nav,reference.reindex(nav.index),rtol=2e-10,atol=2e-6)
                if rule=='U93':
                    np.testing.assert_allclose(nav,known_nav.reindex(nav.index),rtol=2e-10,atol=2e-6)
                trades.append(orders.assign(**tags))
                truncated=market.prepare(name,cache,us.loc[:CUT],end=CUT,plans=prefix[rule])
                tape,_=build_tapes(truncated)
                early,_,_=simulate(truncated,tape['CONTROLLO'],'CONTROLLO',15,0,0,module,engine)
                err=float((nav.loc[early.index]-early).abs().max())
                assert err<2e-6
                checks.append(dict(**tags,prefix_nav_error=err,ledger_error=ledger['max_nav_error']))
            equity=nav.reindex(plan.index)
            monthly.append(pd.DataFrame(dict(date=plan.index[:-1],end=plan.index[1:],
                net=equity.values[1:]/equity.values[:-1]-1)).assign(**tags))
            split=plan.index[plan.index.year>=2024][0]
            for phase,s in [('full',nav),('2020_23',nav.loc[:split]),('dal_2024',nav.loc[split:])]:
                records.append(dict(**tags,phase=phase,**metrics(s,orders,plan.index)))
    for fn,data in [('decisioni',audit),('mensili',pd.concat(monthly)),('ordini',pd.concat(trades)),
                    ('metriche',pd.DataFrame(records)),('verifiche',pd.DataFrame(checks))]:
        save(data,OUT/f'{fn}_{name}.csv.gz')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('market',choices=market.MARKETS)
    p.add_argument('cache',type=Path)
    p.add_argument('inputs',type=Path)
    args=p.parse_args()
    evaluate(args.market,args.cache,args.inputs)
