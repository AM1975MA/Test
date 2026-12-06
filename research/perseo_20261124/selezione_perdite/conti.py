"""Replay sequenziale dell'intera strategia, con stress e verifica su prefisso."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from episodi import WORK, market, state, rotations, simulate, metrics, save, CASES, TRADE, build_tapes
from previsioni import load_episodes


def previous_ledger(name,stem,reference):
    if reference=='U109':
        from episodi import PROJECT
        label='INTRAMESE' if name=='TR' else 'SOSTITUTO'
        path=PROJECT/f'u109/risultati/{stem}_{name}.csv.gz'
    else:
        label='SETTORI'
        path=reference/f'{stem}_settori_{name}.csv.gz'
    frame=pd.read_csv(path,parse_dates=['date'])
    return frame[frame.method.eq(label)]


def replay(name,inputs,out,previous):
    ref={name_: {stem:previous_ledger(name,stem,location) for stem in ('nav','ordini')}
         for name_,location in [('U109','U109'),('SETTORI',previous)]}
    cache=WORK/'corrette'
    macro=market.macro(inputs,cache)
    mod,engine=market.load_reentry(inputs)
    clock=rotations('selezione_regionale.csv',name).index
    frames=[];journals=[];stats=[];verification=[];stored={}
    for span in ('full','prefix'):
        parent=state(name,span)
        series=load_episodes(out,span)
        series=series[series.market==name].set_index('date')
        pred=pd.read_csv(out/f'previsioni_{span}.csv',parse_dates=['date'])
        for rule in ('U109','SETTORI','SETTORI_DOPO','MEDIA','FILTRO','LOCALE','GERARCHICO','SEGNO_EX_POST'):
            if rule=='SEGNO_EX_POST' and span=='prefix':continue
            if rule=='U109': chosen=[]
            elif rule=='SETTORI': chosen=series.index
            elif rule=='SETTORI_DOPO': chosen=pred.query("market==@name and method=='FILTRO' and formed").date
            elif rule=='SEGNO_EX_POST':
                dates=pred.query("market==@name and method=='FILTRO' and formed").date
                chosen=series.index[series.index.isin(dates)&(series.y>0)]
            else: chosen=pred.query('market==@name and method==@rule and accept').date
            plan=parent.plans.copy()
            for date in chosen:
                s=series.loc[date]
                assert plan.at[date,s.slot]==s.old
                plan.at[date,s.slot]=s.new
            m=market.prepare(name,cache,macro.loc[:parent.days[-1]],end=parent.days[-1],plans=plan)
            assert m.reserve.target.eq(1).all() and m.reserve.target_benchmark.eq(0).all()
            tape=build_tapes(m)[0]['CONTROLLO']
            for fee,lag in (CASES[:1] if rule=='SEGNO_EX_POST' else CASES):
                nav,trades,audit=simulate(m,tape,'CONTROLLO',fee,lag,0,mod,engine)
                key=rule,fee,lag
                tags=dict(market=name,method=rule,bps=fee,lag=lag)
                ref_err=prefix_err=np.nan
                if span=='prefix':
                    big,done=stored[key]
                    prefix_err=float((big.reindex(nav.index)-nav).abs().max())
                    assert prefix_err<2e-6
                    pd.testing.assert_frame_equal(trades,done[done.date<nav.index[-1]].reset_index(drop=True),atol=2e-6,rtol=1e-10)
                else:
                    if rule in ref:
                        baseline=ref[rule]['nav'].query('bps==@fee and lag==@lag').set_index('date').nav
                        assert nav.index.equals(baseline.index)
                        ref_err=float((nav-baseline).abs().max())
                        assert ref_err<2e-6
                        if rule=='SETTORI' or (fee,lag)==(15,0):
                            o=ref[rule]['ordini'].query('bps==@fee and lag==@lag')[TRADE].reset_index(drop=True)
                            pd.testing.assert_frame_equal(trades,o,atol=2e-6,rtol=1e-10)
                    stored[key]=nav,trades
                    frames.append(nav.rename('nav').rename_axis('date').reset_index().assign(**tags))
                    journals.append(trades.assign(**tags))
                    cut=clock[clock.year==2024][0]
                    for period,v in [('full',nav),('pre2024',nav.loc[:cut]),('dal2024',nav.loc[cut:])]:
                        stats.append(dict(**tags,phase=period,**metrics(v,trades,clock)))
                verification.append(dict(**tags,span=span,ledger_err=audit['max_nav_error'],prefix_err=prefix_err,ref_err=ref_err))
    for stem,d in [('nav',pd.concat(frames)),('ordini',pd.concat(journals)),('verifiche',pd.DataFrame(verification)),('conti',pd.DataFrame(stats))]:
        save(d,out/f'{stem}_{name}.csv.gz')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('market',choices=market.MARKETS)
    p.add_argument('inputs',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('previous',type=Path)
    a=p.parse_args()
    replay(a.market,a.inputs,a.out,a.previous)
