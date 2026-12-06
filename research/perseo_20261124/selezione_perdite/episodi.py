"""Confronti isolati per piano U109. La previsione riceve solo prezzi preordine."""
import argparse
import os
import pickle
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
PROJECT=Path(os.environ.get('PERSEO_PROJECT',HERE.parent)).resolve()
PREVIOUS=Path(os.environ.get('PERSEO_ECON',HERE.parent/'econofisica')).resolve()
sys.path.insert(0,str(PREVIOUS))
from replay import WORK, market, rotations, simulate, metrics, save, CASES
from settori import prepare as sector_proposals
from prova import build_tapes

X=['gap_sector','gap_momentum','log_downside_ratio','tracking_vol']
TRADE=['date','ticker','kind','price','notional','fee']


def archived(name,stem):
    label='INTRAMESE' if name=='TR' else 'SOSTITUTO'
    d=pd.read_csv(PROJECT/f'u109/risultati/{stem}_{name}.csv.gz',parse_dates=['date'])
    return d.query('method==@label and bps==15 and lag==0').reset_index(drop=True)


def state(name,span):
    with (WORK/f'{name}_{span}.pkl').open('rb') as f:
        return pickle.load(f)[0]


def decide_inputs(m,cache):
    _,choices,forecasts,_=sector_proposals(m,cache)
    accepted=choices.query("method=='SETTORI' and final!=old").copy()
    f=forecasts.set_index(['date','ticker'])[['SETTORI','DIRETTO']]
    with np.load(cache/(m.name+'.npz')) as bars:
        n=pd.DatetimeIndex(bars['dates']).searchsorted(m.days[-1],side='right')
        dates=pd.DatetimeIndex(bars['dates'][:n])
        ids=pd.Index(bars['names'])
        px=bars['close'][:n]
    ret=np.full_like(px,np.nan)
    ret[1:]=px[1:]/px[:-1]-1
    result=[]
    for row in accepted.itertuples():
        d=row.date
        t=dates.get_loc(d)
        old,candidate=f.loc[(d,row.old)],f.loc[(d,row.final)]
        s=dict(market=m.name,date=d,known=row.known,slot=row.slot,old=row.old,new=row.final,keep=row.keep,
               gap_sector=candidate.SETTORI-old.SETTORI,gap_momentum=candidate.DIRETTO-old.DIRETTO)
        w=m.plans.at[d,'quota_a_se_coppia']
        w=w if np.isfinite(w) else .5
        w=w if row.slot=='a' else 1-w
        sample=ret[max(0,t-63):t,ids.get_indexer([row.old,row.final,row.keep])]
        sample=sample[np.isfinite(sample).all(axis=1)]
        risk=np.nan;te=np.nan
        if len(sample)>=50:
            ro,rn,rk=sample.T
            def downside(port):
                return max(1e-4,np.sqrt(np.mean(np.minimum(port,0.)**2)))
            risk=np.log(downside(w*rn+(1-w)*rk)/downside(w*ro+(1-w)*rk))
            te=np.std(rn-ro,ddof=1)
        result.append(dict(**s,weight=w,n63=len(sample),log_downside_ratio=risk,tracking_vol=te))
    return pd.DataFrame(result)


def episode(m,s,end,cache,us,module,engine,ref,trades):
    plan=m.plans.loc[:end].copy()
    assert plan.at[s.date,s.slot]==s.old
    plan.at[s.date,s.slot]=s.new
    alt=market.prepare(m.name,cache,us.loc[:end],end=end,plans=plan)
    assert alt.reserve.target.eq(1).all() and alt.reserve.target_benchmark.eq(0).all()
    tape=build_tapes(alt)[0]['CONTROLLO']
    nav,orders,audit=simulate(alt,tape,'CONTROLLO',15,0,0,module,engine)
    left=nav.loc[:s.date]
    error=float((left-ref.reindex(left.index)).abs().max())
    assert error<2e-6
    pd.testing.assert_frame_equal(orders.loc[orders.date<s.date,TRADE].reset_index(drop=True),
                                  trades.loc[trades.date<s.date,TRADE].reset_index(drop=True),atol=2e-6,rtol=1e-10)
    logs=[]
    fees={}
    for arm,j in [('U109',trades),('CAMBIO',orders)]:
        here=j.loc[(j.date>=s.date)&(j.date<end),TRADE].copy()
        logs.append(here.assign(origin=s.date,arm=arm,market=m.name))
        fees[arm]=here.fee.sum()
    return dict(end=end,initial=nav.at[s.date],v_keep=ref.at[end],v_change=nav.at[end],
                y=np.log(nav.at[end]/ref.at[end]),fee_keep=fees['U109'],fee_change=fees['CAMBIO'],
                pre_error=error,ledger_error=audit['max_nav_error']),pd.concat(logs,ignore_index=True)


def generate(name,span,inputs,output):
    output.mkdir(exist_ok=True,parents=True)
    m=state(name,span)
    cache=WORK/'corrette'
    us=market.macro(inputs,cache)
    module,engine=market.load_reentry(inputs)
    ref=archived(name,'nav').set_index('date').nav
    trades=archived(name,'ordini')
    data=decide_inputs(m,cache)
    outcomes=[];logs=[]
    for i,s in enumerate(data.itertuples()):
        j=m.plans.index.searchsorted(s.date,side='right')
        if j==len(m.plans):continue
        restore=m.plans.index[j]
        k=m.days.get_loc(restore)+1
        if k>=len(m.days):continue
        out,orders=episode(m,s,m.days[k],cache,us,module,engine,ref,trades)
        outcomes.append(dict(date=s.date,restore=restore,**out))
        logs.append(orders)
        if i%10==0:print(name,span,i+1,'/',len(data),flush=True)
    data=data.merge(pd.DataFrame(outcomes),on='date',how='left')
    save(data,output/f'episodi_{name}_{span}.csv')
    if span=='full':
        save(pd.concat(logs),output/f'ordini_episodi_{name}.csv.gz')
    print(name,span,'completo',len(data),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('market',choices=market.MARKETS)
    p.add_argument('span',choices=['full','prefix'])
    p.add_argument('inputs',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    generate(a.market,a.span,a.inputs,a.output)
