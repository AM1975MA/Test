"""Trasformazione delle probabilità in un ordine, con identici veti e costi nativi."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from dati import WORK, market, MARKETS, save
from modelli import METHODS
from conferma import run as replay
from episodi import archived, TRADE


def veto(name,reference,base):
    with np.load(WORK/'corrette'/f'{name}.npz') as raw:
        n=pd.DatetimeIndex(raw['dates']).searchsorted(base.days[-1],side='right')
        calendar=pd.DatetimeIndex(raw['dates'][:n])
        ids=pd.Index(raw['names']);cl=raw['close'][:n]
    ok={}
    for _,g in reference.groupby('rank'):
        plan=base.plans.loc[g.date].copy()
        for r in g.itertuples():
            slot='a' if plan.at[r.date,'a']==r.old else 'b'
            assert plan.at[r.date,slot]==r.old
            plan.at[r.date,slot]=r.ticker
        qualified=market.reserve_confirm(name,plan)
        for r,confirmed in zip(g.itertuples(),qualified):
            eligible=True
            if not confirmed and pd.notna(plan.at[r.date,'trend_riserva']):
                k=calendar.get_loc(r.date)
                ab=ids.get_indexer(plan.loc[r.date,['a','b']])
                h=np.diff(np.log(cl[max(0,k-64):k,ab]),axis=0)
                h=h[np.isfinite(h).all(axis=1)]
                if len(h)>=45 and np.corrcoef(h.T)[0,1]>=.8:eligible=False
            ok[r.date,r.ticker]=eligible
    return ok


def plans_for(name,span,base,out,extra=False,factors=False):
    frame=pd.read_csv(out/f'previsioni_{span}.csv.gz',parse_dates=['date','known','end'])
    if factors:
        frame=pd.read_csv(out/f'previsioni_fattori_{span}.csv.gz',parse_dates=['date','known','end'])
    if extra:
        add=pd.read_csv(out/f'componenti_{span}.csv.gz',parse_dates=['date','known','end'])
        frame=pd.concat([frame[frame.method=='RANGO'],add],ignore_index=True)
    frame=frame[frame.market==name].copy()
    check=veto(name,frame[frame.method=='RANGO'],base)
    plans={rule:base.plans.copy() for rule in ['U109',*frame.method.unique()]}
    signals=[];realized=[];actions=[]
    for date,block in frame.groupby('date'):
        old=block.old.iloc[0];slot='a' if base.plans.at[date,'a']==old else 'b'
        row=dict(origin=date,date=date,known=block.known.iloc[0],old=old)
        obs=dict(origin=date,end=block.end.iloc[0])
        for method,s in block.groupby('method'):
            allowed=s[s.apply(lambda v:check[date,v.ticker],axis=1)].dropna(subset=['p','G','L'])
            order=allowed.sort_values(['p','rank'],ascending=[False,True],kind='stable')
            chosen=old; p=benefit=np.nan
            spread=0.
            limit=.003+2/(10000*s.weight.iloc[0])
            if len(order):
                r=order.iloc[0]
                p=r.p;benefit=p*r.G-(1-p)*r.L
                if benefit>limit:
                    chosen=r.ticker;spread=r.spread
            plans[method].at[date,slot]=chosen
            actions.append(dict(market=name,date=date,method=method,known=row['known'],old=old,
                                chosen=chosen,p=p,expected_spread=benefit,hurdle=limit,formed=s.formed.iloc[0]))
            row[method]=chosen;obs[method+'_spread']=spread
        signals.append(row)
        if pd.notna(obs['end']):realized.append(obs)
    if span=='full': save(pd.DataFrame(actions),out/(('azioni_fattori_' if factors else 'azioni_componenti_' if extra else 'azioni_')+name+'.csv'))
    return plans,pd.DataFrame(signals),pd.DataFrame(realized)


def verify_native(name,out,tag='sfida'):
    nav=pd.read_csv(out/f'nav_{tag}_{name}.csv.gz',parse_dates=['date']).query("method=='U109' and lag==0 and bps==15")
    orders=pd.read_csv(out/f'ordini_{tag}_{name}.csv.gz',parse_dates=['date']).query("method=='U109' and lag==0 and bps==15")
    baseline=archived(name,'nav')
    assert list(nav.date)==list(baseline.date)
    err=float(np.abs(nav.nav.to_numpy()-baseline.nav.to_numpy()).max())
    assert err<2e-6
    pd.testing.assert_frame_equal(orders[TRADE].reset_index(drop=True),archived(name,'ordini')[TRADE].reset_index(drop=True),atol=2e-6,rtol=1e-10)
    save(pd.DataFrame([dict(market=name,orders=len(orders),max_nav_error=err)]),out/f'parita_{name}.csv')


if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('market',choices=MARKETS);a.add_argument('inputs',type=Path);a.add_argument('out',type=Path)
    a.add_argument('--componenti',action='store_true')
    a.add_argument('--fattori',action='store_true')
    p=a.parse_args()
    tag='fattori' if p.fattori else 'componenti' if p.componenti else 'sfida'
    def builder(name,span,base,out):return plans_for(name,span,base,out,extra=p.componenti,factors=p.fattori)
    replay(p.market,p.inputs,p.out,builder,tag)
    verify_native(p.market,p.out,tag)
