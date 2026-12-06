"""Trasferisce le posizioni effettive U90 dopo la prima seduta, con esecuzione dalla seconda."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

from selezione import (HERE,PROJECT,OUT,CUT,market,frame,metadata,weight_signal,HOMOLOGUES,
                       rotations,build_tapes,simulate,metrics,save)
import warnings


def book_at_close(name, dates, until):
    hist=PROJECT/'u87_esecuzione'
    split=pd.Timestamp('2026-07-01')
    history=pd.read_csv(hist/'NASTRO_STORIA.csv.gz',parse_dates=['date']).query('market==@name and date<@split')
    tail=pd.read_csv(hist/f'NASTRO_CODA_{name}.csv.gz',parse_dates=['date']).query('date>=@split')
    marks=pd.concat([history,tail]).query('date<=@until').pivot(index='date',columns='ticker',values='mark')
    j=pd.read_csv(PROJECT/f'u90/risultati/ORDINI_{name}.csv.gz',parse_dates=['date']).query(
        "method=='MOMENTUM_2020' and bps==15 and lag==0 and date<=@until")
    units=j.assign(q=j.signed_notional/j.price).pivot_table(index='date',columns='ticker',values='q',aggfunc='sum')
    units=units.reindex(marks.index,fill_value=0.).fillna(0.).cumsum()
    assert units.min().min()>-1e-7
    result={}
    for day in dates:
        qty=units.loc[day]
        qty=qty[qty>1e-7]
        value=qty*marks.loc[day,qty.index]
        assert value.notna().all()
        result[day]=value.sort_values(ascending=False,kind='stable').index.tolist()
    return result


def selection(name,cache,end):
    original=rotations('selezione_regionale.csv',name).loc[:end]
    meta=metadata(name)
    with np.load(cache/(name+'.npz')) as bars:
        days=pd.DatetimeIndex(bars['dates'])
        n=days.searchsorted(end,side='right')
        days=days[:n]
        names=pd.Index(bars['names'])
        op,cl=(pd.DataFrame(bars[k][:n],index=days,columns=names) for k in ('open','close'))
    formations=original.index[original.index.isin(days[days<days[-1]])]
    donor=book_at_close(name,formations,end)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        df=frame(name,cache,end)[['ticker','family','cluster','date','known']]
    by_day={d:g for d,g in df.groupby('date')}
    plans={}; traces=[]
    for rule in ['POSIZIONI','U93_SECONDA_SEDUTA']:
        initial=original.iloc[0].copy()
        initial[['a','b','quota_a_se_coppia','quota_b_se_coppia']]=[None,None,np.nan,np.nan]
        rows=[(original.index[0],initial)]
        for day in formations:
            trade=days[days.get_loc(day)+1]
            base=original.loc[day].copy()
            base.known=day
            new=[]
            src=donor[day]
            # If present in addition to two risky holdings, the broad reserve is not a third candidate.
            old_bm={'USA':'SPY','EU':'SXR8.DE','TR':'IE00B5BMR087'}[name]
            if len(src)>2:
                src=[t for t in src if t!=old_bm]
            if rule=='POSIZIONI' and day in by_day:
                g=by_day[day].set_index('family')
                assert g.known.max()<day
                def take(options):
                    for t in options:
                        if t not in meta.index:
                            continue
                        family=meta.at[t,'family']
                        if family not in g.index:
                            continue
                        seg=g.loc[family]
                        if all(family!=f and seg.cluster!=c for _,f,c in new):
                            new.append((seg.ticker,family,seg.cluster))
                            return
                for t in src:
                    if len(new)<2:
                        take([t])
                for t in src:
                    if len(new)<2 and t not in meta.index:
                        take(HOMOLOGUES[name].get(t,[]))
                for t in (base.a,base.b):
                    if len(new)<2:
                        take([t])
            if len(new)==2:
                base.a,base.b=[t for t,_,_ in new]
            if pd.notna(base.a):
                wa,wb,n=weight_signal(op,cl,trade,[base.a,base.b])
                base.quota_a_se_coppia,base.quota_b_se_coppia,base.osservazioni=wa,wb,n
            rows.append((trade,base))
            traces.append(dict(market=name,method=rule,known=day,date=trade,source='|'.join(src),a=base.a,b=base.b))
        plan=pd.DataFrame([p for _,p in rows],index=pd.DatetimeIndex([d for d,_ in rows],name='date'))
        confirms=market.reserve_confirm(name,plan)
        for i,(trade,r) in enumerate(plan.iterrows()):
            if pd.isna(r.a) or confirms[i] or pd.isna(r.trend_riserva):
                continue
            h=np.log(cl[[r.a,r.b]].loc[cl.index<trade].tail(64)).diff().dropna()
            if len(h)>=45 and h.iloc[:,0].corr(h.iloc[:,1])>=.8:
                # The native U93 executor has no external reserve leg. Preserve its published regional
                # pair in this case and verify the external reserve stays inactive in the replay.
                fallback=original.loc[r.known,['a','b']]
                plan.loc[trade,['a','b']]=fallback.values
                if pd.notna(fallback.a):
                    wa,wb,n=weight_signal(op,cl,trade,list(fallback))
                    plan.loc[trade,['quota_a_se_coppia','quota_b_se_coppia','osservazioni']]=[wa,wb,n]
        plans[rule]=plan
    trace=pd.DataFrame(traces)
    for rule,p in plans.items():
        idx=trace.method.eq(rule)
        trace.loc[idx,['a','b']]=p.loc[trace.loc[idx,'date'],['a','b']].values
    return plans,trace


def run(name,cache,inputs):
    end=market.LAST
    plans,audit=selection(name,cache,end)
    early,_=selection(name,cache,CUT)
    us=market.macro(inputs,cache)
    module,engine=market.load_reentry(inputs)
    cal=rotations('selezione_regionale.csv',name).loc[:end].index
    stat=[];monthly=[];orders_all=[];checks=[]
    for rule,plan in plans.items():
        pd.testing.assert_frame_equal(plan.loc[:CUT],early[rule])
        m=market.prepare(name,cache,us,plans=plan)
        assert m.reserve.target.eq(1).all()
        tape,_=build_tapes(m)
        for bps,lag in [(15,0),(30,0),(15,1)]:
            nav,orders,ledger=simulate(m,tape['CONTROLLO'],'CONTROLLO',bps,lag,0,module,engine)
            tags=dict(market=name,method=rule,bps=bps,lag=lag)
            curve=nav.reindex(cal)
            monthly.append(pd.DataFrame(dict(date=cal[:-1],end=cal[1:],net=curve.values[1:]/curve.values[:-1]-1)).assign(**tags))
            split=cal[cal.year>=2024][0]
            for phase,s in [('full',nav),('2020_23',nav.loc[:split]),('dal_2024',nav.loc[split:])]:
                stat.append(dict(**tags,phase=phase,**metrics(s,orders,cal)))
            if (bps,lag)==(15,0):
                short=market.prepare(name,cache,us.loc[:CUT],end=CUT,plans=early[rule])
                tape_pre,_=build_tapes(short)
                pre,_,_=simulate(short,tape_pre['CONTROLLO'],'CONTROLLO',bps,lag,0,module,engine)
                err=float((nav.loc[pre.index]-pre).abs().max())
                assert err<2e-6
                orders_all.append(orders.assign(**tags))
                checks.append(dict(**tags,prefix_nav_error=err,ledger_error=ledger['max_nav_error']))
    for fn,data in [('decisioni',audit),('mensili',pd.concat(monthly)),('ordini',pd.concat(orders_all)),
                    ('metriche',pd.DataFrame(stat)),('verifiche',pd.DataFrame(checks))]:
        save(data,OUT/f'pos_{fn}_{name}.csv.gz')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('market',choices=market.MARKETS)
    p.add_argument('cache',type=Path)
    p.add_argument('inputs',type=Path)
    args=p.parse_args()
    run(args.market,args.cache,args.inputs)
