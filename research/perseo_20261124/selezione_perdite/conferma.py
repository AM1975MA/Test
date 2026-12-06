"""Attesa e conferma con revisione cinque sedute dopo la proposta iniziale."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from episodi import WORK, market, state, rotations, simulate, metrics, save, CASES, build_tapes
from previsioni import load_episodes


def proposals(name,span,base,out):
    d=load_episodes(out,span)
    proposals=d[d.market==name]
    with np.load(WORK/'corrette'/f'{name}.npz') as raw:
        t=pd.DatetimeIndex(raw['dates']).searchsorted(base.days[-1],side='right')
        calendar=pd.DatetimeIndex(raw['dates'][:t])
        tickers=pd.Index(raw['names'])
        op,cl=raw['open'][:t],raw['close'][:t]
    pending=[]
    for s in proposals.itertuples():
        i=base.days.get_loc(s.date)
        if i+5>=len(base.days):continue
        review=base.days[i+5]
        next_plan=base.plans.index.searchsorted(s.date,side='right')
        expiry=base.plans.index[next_plan] if next_plan<len(base.plans) else pd.NaT
        proposed=base.plans.loc[s.date]
        assert proposed[s.slot]==s.old
        hit_new_plan=pd.notna(expiry) and expiry<=review
        cancelled=hit_new_plan or s.date.to_period('M')!=review.to_period('M')
        row=dict(market=name,origin=s.date,date=review,known=base.days[i+4],slot=s.slot,old=s.old,new=s.new,keep=s.keep,
                 a=s.new if s.slot=='a' else s.keep,b=s.new if s.slot=='b' else s.keep,
                 reason='nuovo piano o mese' if cancelled else 'revisione',spread=np.nan)
        if not cancelled:
            k=calendar.get_loc(s.date);j=calendar.get_loc(review)
            ids=tickers.get_indexer([s.old,s.new])
            assert min(ids)>=0
            move=cl[j-1,ids]/op[k,ids]
            if not np.isfinite(move).all():
                row['reason']='quotazioni iniziali mancanti'
            else:
                row['spread']=np.log(move[1]/move[0])
        pending.append(row)
    data=pd.DataFrame(pending)
    checks=data[data.reason.eq('revisione')].set_index('date')
    assert checks.index.is_unique
    confirms=market.reserve_confirm(name,checks)
    for (date,s),confirmed in zip(checks.iterrows(),confirms):
        if confirmed or pd.isna(base.plans.at[s.origin,'trend_riserva']):continue
        k=calendar.get_loc(date)
        ab=tickers.get_indexer([s.a,s.b])
        r=np.diff(np.log(cl[max(0,k-64):k,ab]),axis=0)
        valid=r[np.isfinite(r).all(axis=1)]
        if len(valid)>=45 and np.corrcoef(valid.T)[0,1]>=.8:
            data.loc[data.date.eq(date)&data.origin.eq(s.origin),'reason']='veto riserva'
    plans={}
    for rule in ('ATTESA5','CONFERMA5'):
        ok=data.reason.eq('revisione')
        if rule=='CONFERMA5':ok=ok&data.spread.gt(0)
        data[rule]=ok
        revised=base.plans.copy()
        for s in data[ok].itertuples():
            row=base.plans.loc[s.origin].copy()
            row[s.slot]=s.new
            row.known=s.known
            assert row.known<s.date and s.date not in revised.index
            revised.loc[s.date]=row
        plans[rule]=revised.sort_index()
    # Realised diagnostic after the order; never read by either trading policy.
    diagnostics=[]
    for s in data[data.ATTESA5].itertuples():
        j=base.plans.index.searchsorted(s.date,side='right')
        if j>=len(base.plans.index):continue
        end=base.plans.index[j]
        ix=tickers.get_indexer([s.old,s.new])
        gains=op[calendar.get_loc(end),ix]/op[calendar.get_loc(s.date),ix]
        if np.isfinite(gains).all():
            diagnostics.append(dict(origin=s.origin,end=end,subsequent_spread=gains[1]-gains[0]))
    return plans,data,pd.DataFrame(diagnostics)


def run(name,inputs,out,builder=proposals,tag="conferma"):
    cache=WORK/'corrette'
    macro=market.macro(inputs,cache)
    mod,engine=market.load_reentry(inputs)
    clock=rotations('selezione_regionale.csv',name).index
    frames=[];orders=[];stats=[];verification=[];stored={}
    for span in ('full','prefix'):
        parent=state(name,span)
        plans,signals,diag=builder(name,span,parent,out)
        if span=='full':
            all_signals,all_diag=signals,diag
            save(signals.merge(diag,on='origin',how='left'),out/f'segnali_{tag}_{name}.csv')
        else:
            pd.testing.assert_frame_equal(signals,all_signals[all_signals.date<=parent.days[-1]].reset_index(drop=True))
            pd.testing.assert_frame_equal(diag,all_diag[all_diag.end<=parent.days[-1]].reset_index(drop=True))
        for rule,plan in plans.items():
            m=market.prepare(name,cache,macro.loc[:parent.days[-1]],end=parent.days[-1],plans=plan)
            assert m.reserve.target.eq(1).all() and m.reserve.target_benchmark.eq(0).all()
            tape=build_tapes(m)[0]['CONTROLLO']
            for fee,lag in CASES:
                nav,trades,audit=simulate(m,tape,'CONTROLLO',fee,lag,0,mod,engine)
                key=rule,fee,lag
                tags=dict(market=name,method=rule,bps=fee,lag=lag)
                err=np.nan
                if span=='prefix':
                    big,done=stored[key]
                    err=float((big.reindex(nav.index)-nav).abs().max())
                    assert err<2e-6
                    pd.testing.assert_frame_equal(trades,done[done.date<nav.index[-1]].reset_index(drop=True),atol=2e-6,rtol=1e-10)
                else:
                    stored[key]=nav,trades
                    frames.append(nav.rename('nav').rename_axis('date').reset_index().assign(**tags))
                    orders.append(trades.assign(**tags))
                    cut=clock[clock.year==2024][0]
                    for period,v in [('full',nav),('pre2024',nav.loc[:cut]),('dal2024',nav.loc[cut:])]:
                        stats.append(dict(**tags,phase=period,**metrics(v,trades,clock)))
                verification.append(dict(**tags,span=span,ledger_err=audit['max_nav_error'],prefix_err=err))
    for stem,d in [('nav',pd.concat(frames)),('ordini',pd.concat(orders)),('verifiche',pd.DataFrame(verification)),('conti',pd.DataFrame(stats))]:
        save(d,out/f'{stem}_{tag}_{name}.csv.gz')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('market',choices=market.MARKETS)
    p.add_argument('inputs',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    run(a.market,a.inputs,a.out)
