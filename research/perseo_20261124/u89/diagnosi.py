"""Verifica dei saldi, incertezza appaiata e opportunità nella coppia originaria."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from archivi_u89 import OUT,MARKETS,bars,save,u75

def interval(values):
    a=np.asarray(values,dtype=float);n=len(a)
    if n<12:return np.nan,np.nan
    rng=np.random.default_rng(8912)
    starts=rng.integers(0,n,(5000,(n+5)//6))
    idx=((starts[:,:,None]+np.arange(6))%n).reshape(5000,-1)[:,:n]
    return np.quantile(a[idx].mean(axis=1),[.025,.975])

def simple_profile(values,dates,market,method,ref):
    returns=values.reindex(dates).pct_change().dropna()
    diff=returns[method]-returns[ref];low,high=interval(diff)
    return dict(market=market,method=method,ref=ref,cycles=len(diff),mean=diff.mean(),lo=low,hi=high)

def main(cache):
    pairs=pd.read_csv(OUT/'MARGINE_TEORICO.csv',parse_dates=['date'])
    scored=pd.read_csv(OUT/'PREVISIONI.csv.gz',parse_dates=['date']).set_index(['market','date','ticker'])
    weights=[]
    for p in pairs.itertuples():
        a=(p.market,p.date,p.a);b=(p.market,p.date,p.b)
        if a not in scored.index or b not in scored.index:continue
        side=np.sign(scored.at[a,'forecast']-scored.at[b,'forecast'])
        advantage=side*(p.ret_a-p.ret_b)
        weights.append(dict(market=p.market,date=p.date,correct=(advantage>0),delta_eq=advantage/6))
    save(pd.DataFrame(weights),'DIAGNOSI_PESI_COPPIA.csv')
    audit=[];results=[]
    for suffix in ['', '_RENDIMENTO','_SCORTE']:
        plans=pd.read_csv(OUT/f'PIANI{suffix}.csv',parse_dates=['date'])
        nav=pd.read_csv(OUT/f'NAV{suffix}.csv.gz',parse_dates=['date'])
        orders=pd.read_csv(OUT/f'ORDINI{suffix}.csv.gz',parse_dates=['date','segnale'])
        for market in MARKETS:
            op,_=bars(cache,market)
            group=nav[nav.market.eq(market)]
            for (method,bps,lag),g in group.groupby(['method','bps','lag']):
                g=g.set_index('date').sort_index()
                o=orders.query('market==@market and method==@method and bps==@bps and lag==@lag')
                for t,r in o.groupby('ticker'):
                    np.testing.assert_allclose(op.loc[r.date,t],r.price,rtol=1.e-10)
                np.testing.assert_allclose(o.fee,1+o.notional.abs()*bps/1.e4,rtol=1.e-10)
                delta=o.groupby('date').notional.sum().reindex(g.index,fill_value=0)
                fees=o.groupby('date').fee.sum().reindex(g.index,fill_value=0)
                cash=g.nav.iloc[0]-(delta+fees).cumsum()
                np.testing.assert_allclose(cash,g.cash_post,atol=.00005,rtol=0.)
                units=o.assign(units=o.notional/o.price).pivot_table(index='date',columns='ticker',values='units',aggfunc='sum').reindex(g.index).fillna(0.).cumsum()
                hist=units.shift(1).fillna(0);mark=op[units.columns].ffill().reindex(g.index)
                rebuilt=(hist*mark).sum(axis=1)+cash.shift(1).fillna(g.nav.iloc[0])
                error=(rebuilt-g.nav).abs().max()
                assert error<.0001 and (o.date>=o.segnale).all()
                audit.append(dict(market=market,method=method,bps=bps,lag=lag,variant=suffix,max_abs_nav=error,orders=len(o),days=len(g)))
            ref=u75(market)
            w=group.query('bps==15 and lag==0').pivot(index='date',columns='method',values='nav')
            w['U75']=ref.reindex(w.index)
            dates=plans[plans.market.eq(market)].date.drop_duplicates().sort_values()
            if suffix=='_SCORTE': comps=[('PREZZI_E_SCORTE','PREZZI'),('PREZZI_E_SCORTE','U75')]
            else:comps=[('GLOBALE_CASH','U75'),('GLOBALE','LOCALE'),('LOCALE_CASH','LOCALE'),('GLOBALE_CASH','GLOBALE')]
            for me,rf in comps:results.append(dict(variant=suffix,**simple_profile(w,dates,market,me,rf)))
    flow=pd.read_csv(OUT/'NAV_FLUSSI.csv.gz',parse_dates=['date']).query('bps==15 and lag==0').pivot(index='date',columns='method',values='nav')
    dates=pd.read_csv(OUT/'DECISIONI_FLUSSI.csv',parse_dates=['date']).date
    results.append(dict(variant='FLUSSI',**simple_profile(flow,dates,'USA','FLUSSO','U75')))
    save(pd.DataFrame(audit),'VERIFICA_CONTI.csv');save(pd.DataFrame(results),'INTERVALLI.csv')
    profile=[]
    for market,g in pd.DataFrame(weights).groupby('market'):
        low,high=interval(g.delta_eq)
        profile.append(dict(market=market,n=len(g),hit=g.correct.mean(),mean=g.delta_eq.mean(),lo=low,hi=high))
    save(pd.DataFrame(profile),'SINTESI_PESI_COPPIA.csv')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cache',type=Path);main(p.parse_args().cache)
