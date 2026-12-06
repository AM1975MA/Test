"""Confronto fra momentum proprio e proiezione sui modi collettivi escluso il titolo stesso."""
import argparse
import pickle
import warnings
import numpy as np
import pandas as pd
from replay import WORK, PROJECT, market, rotations, simulate, metrics, save, CASES
from prova import frame, build_tapes


def scores(past, recent):
    count = np.isfinite(past).sum(axis=0)
    n21 = np.isfinite(recent).sum(axis=0)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)
        sigma = np.nanstd(past,axis=0,ddof=1)
    good = (count>=100)&(n21>=17)&np.isfinite(recent[-1])&(sigma>1e-10)
    ids=np.flatnonzero(good)
    if len(ids)<8:
        return ids,np.full(len(ids),np.nan),np.full(len(ids),np.nan),0
    x=past[:,ids]
    x=np.nan_to_num(x-np.nanmean(x,axis=0))
    x/=np.linalg.norm(x,axis=0)
    z=np.tanh(np.nansum(recent[:,ids],axis=0)/(np.sqrt(n21[ids])*sigma[ids]))
    # Work in time space when the catalog contains more families than observations.
    if len(ids)>len(x):
        ev,u=np.linalg.eigh(x@x.T)
    else:
        ev,u=np.linalg.eigh(x.T@x)
    take=ev>(1+np.sqrt(len(ids)/len(x)))**2
    take[-1]=False
    modes=int(take.sum())
    if not modes:
        return ids,z,np.full(len(ids),np.nan),0
    v=(x.T@u[:,take])/np.sqrt(ev[take]) if len(ids)>len(x) else u[:,take]
    diag=(v*v).sum(axis=1)
    # P is idempotent: sum_{j!=i} P_ij^2=P_ii-P_ii^2.
    norm=np.sqrt(np.maximum(0,diag*(1-diag)))
    group=np.divide(v@(v.T@z)-diag*z,norm,out=np.full_like(z,np.nan),where=norm>1e-10)
    return ids,z,group,modes


def prepare(m,cache):
    name=m.name
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        roster=frame(name,cache,m.days[-1])[['date','known','ticker','family','cluster']]
    groups={d:g.set_index('ticker').sort_index() for d,g in roster.groupby('date')}
    formations=pd.DatetimeIndex(sorted(groups))
    with np.load(cache/(name+'.npz')) as bars:
        n=pd.DatetimeIndex(bars['dates']).searchsorted(m.days[-1],side='right')
        calendar=pd.DatetimeIndex(bars['dates'][:n])
        tickers=pd.Index(bars['names'])
        px=bars['close'][:n];opens=bars['open'][:n]
    lr=np.diff(np.log(px),axis=0,prepend=np.full((1,len(tickers)),np.nan))
    plans={rule:m.plans.copy() for rule in ('SETTORI','DIRETTO')}
    choices=[];forecasts=[]
    for day,base in m.plans.iterrows():
        if pd.isna(base.a) or pd.isna(base.b):continue
        pos=formations.searchsorted(day,side='right')-1
        t=calendar.get_loc(day)
        if pos<0 or t<147:continue
        roster_day=formations[pos]; pool=groups[roster_day]
        assert pool.known.max()<day and pool.family.is_unique
        w=base.quota_a_se_coppia
        slot='a' if np.isfinite(w) and w<.5 else 'b'
        old=base[slot]; keep=base['b' if slot=='a' else 'a']
        if old not in pool.index or keep not in pool.index:continue
        cols=tickers.get_indexer(pool.index)
        assert np.all(cols>=0)
        ids,z,sector,n_modes=scores(lr[t-147:t-21,cols],lr[t-21:t,cols])
        table=pool.iloc[ids].assign(SETTORI=sector,DIRETTO=z)
        allowed=table[(table.family!=pool.at[keep,'family'])&(table.cluster!=pool.at[keep,'cluster'])]
        for row in allowed.itertuples():
            forecasts.append(dict(date=day,ticker=row.Index,old=old,keep=keep,known=calendar[t-1],
                                  roster_date=roster_day,n_modes=n_modes,SETTORI=row.SETTORI,DIRETTO=row.DIRETTO))
        for rule,plan in plans.items():
            ranked=allowed[rule].dropna().sort_values(ascending=False,kind='stable')
            proposed=old
            if old in ranked.index and ranked[old]<0 and ranked.iloc[0]>0:proposed=ranked.index[0]
            plan.at[day,slot]=proposed
            choices.append(dict(date=day,known=calendar[t-1],method=rule,slot=slot,old=old,keep=keep,proposed=proposed))
    audit=pd.DataFrame(choices)
    for rule,plan in plans.items():
        subset=audit.method.eq(rule)&audit.proposed.ne(audit.old)
        days=audit.loc[subset,'date']
        if len(days):
            confirms=market.reserve_confirm(name,plan.loc[days])
            for day,confirmed in zip(days,confirms):
                row=plan.loc[day]
                h=pd.DataFrame(lr[max(0,calendar.get_loc(day)-63):calendar.get_loc(day),
                                  tickers.get_indexer([row.a,row.b])]).dropna()
                if not confirmed and pd.notna(row.trend_riserva) and len(h)>=45 and h.iloc[:,0].corr(h.iloc[:,1])>=.8:
                    plan.loc[day,['a','b']]=m.plans.loc[day,['a','b']]
        for i,s in audit[audit.method.eq(rule)].iterrows():
            audit.at[i,'final']=plan.at[s.date,s.slot]
    # Frozen scores/plans above. Forward diagnostics only below.
    forecasts=pd.DataFrame(forecasts)
    ends=m.plans.index.union(m.days[[-1]])
    diagnostics=[]
    for day,g in forecasts.groupby('date'):
        j=ends.searchsorted(day,side='right')
        if j==len(ends):continue
        end=ends[j]; indices=tickers.get_indexer(g.ticker)
        realised=opens[calendar.get_loc(end),indices]/opens[calendar.get_loc(day),indices]-1
        diagnostics.append(g.assign(end=end,ret=realised))
    return plans,audit,forecasts,pd.concat(diagnostics,ignore_index=True)


def run(name,inputs,out):
    out.mkdir(exist_ok=True,parents=True)
    clock=rotations('selezione_regionale.csv',name).index
    module,engine=market.load_reentry(inputs)
    cache=WORK/'corrette'
    macro=market.macro(inputs,cache)
    stats=[];navs=[];orders=[];checks=[];stored={}
    for span in ('full','prefix'):
        with (WORK/f'{name}_{span}.pkl').open('rb') as src:parent,_=pickle.load(src)
        plans,choices,signals,diagnostics=prepare(parent,cache)
        if span=='full':
            all_signals,all_choices=signals,choices
            save(diagnostics,out/f'previsioni_settori_{name}.csv.gz')
            save(choices,out/f'cambi_settori_{name}.csv.gz')
        else:
            for small,big in ((signals,all_signals),(choices,all_choices)):
                pd.testing.assert_frame_equal(small,big[big.date<=parent.days[-1]].reset_index(drop=True))
        for method,plan in plans.items():
            m=market.prepare(name,cache,macro.loc[:parent.days[-1]],end=parent.days[-1],plans=plan)
            assert m.reserve.target.eq(1).all() and m.reserve.target_benchmark.eq(0).all()
            target=build_tapes(m)[0]['CONTROLLO']
            for fee,lag in CASES:
                nav,trades,qa=simulate(m,target,'CONTROLLO',fee,lag,0,module,engine)
                key=method,fee,lag
                tags=dict(market=name,method=method,bps=fee,lag=lag)
                if span=='prefix':
                    big,done=stored[key]
                    err=float((big.reindex(nav.index)-nav).abs().max())
                    assert err<2e-6
                    pd.testing.assert_frame_equal(trades,done[done.date<nav.index[-1]].reset_index(drop=True),atol=2e-6,rtol=1e-10)
                    checks.append(dict(**tags,span=span,ledger_err=qa['max_nav_error'],prefix_err=err))
                else:
                    stored[key]=nav,trades
                    navs.append(nav.rename('nav').rename_axis('date').reset_index().assign(**tags))
                    orders.append(trades.assign(**tags))
                    cut=clock[clock.year==2024][0]
                    for phase,sub in [('full',nav),('pre2024',nav.loc[:cut]),('dal2024',nav.loc[cut:])]:
                        stats.append(dict(**tags,phase=phase,**metrics(sub,trades,clock)))
                    checks.append(dict(**tags,span=span,ledger_err=qa['max_nav_error']))
    for stem,data in [('conti',pd.DataFrame(stats)),('nav',pd.concat(navs)),('ordini',pd.concat(orders)),('verifiche',pd.DataFrame(checks))]:
        save(data,out/f'{stem}_settori_{name}.csv.gz')


if __name__=='__main__':
    from pathlib import Path
    p=argparse.ArgumentParser()
    p.add_argument('market',choices=market.MARKETS)
    p.add_argument('inputs',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    run(args.market,args.inputs,args.output)
