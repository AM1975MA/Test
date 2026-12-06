"""Confronti abbinati alle stesse aperture, con esclusioni di anni complete."""
from pathlib import Path
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent
OUT=HERE/'risultati'


def annualized(group,field):
    elapsed=(group.end-group.date).dt.days.sum()/365.2425
    return np.expm1(np.log1p(group[field]).sum()/elapsed)


def run():
    shadow=pd.read_csv(OUT/'filtro_nav.csv.gz',parse_dates=['date'])
    details=[];annual=[];drop=[];common=[]
    for market in ['USA','EU','TR']:
        x=pd.concat([pd.read_csv(OUT/f'{prefix}mensili_{market}.csv.gz',parse_dates=['date','end'])
                     for prefix in ('','pos_')],ignore_index=True)
        x=x.pivot(index=['bps','lag','date','end'],columns='method',values='net').reset_index()
        for (bps,lag),full in x.groupby(['bps','lag']):
            g=full.copy()
            hist=shadow.query('market==@market and bps==@bps and lag==@lag').set_index('date')
            if hist.empty:
                truth=pd.read_csv(PROJECT/f'u90/risultati/NAV_{market}.csv.gz',parse_dates=['date']).query(
                    "method=='MOMENTUM_2020' and bps==@bps and lag==@lag").set_index('date').nav
            else:
                truth=hist.shadow
                g['FILTRO_U90']=hist.filtered.reindex(g.end).values/hist.filtered.reindex(g.date).values-1
            g['U90']=truth.reindex(g.end).values/truth.reindex(g.date).values-1
            assert g.notna().all().all() and len(g)==82
            methods=[c for c in g if c not in ('bps','lag','date','end')]
            years=g.date.dt.year
            for method in methods:
                base=g.groupby(years)[method].agg(lambda v: np.prod(1+v)-1)
                best=int(base.loc[base.index<2026].idxmax())
                for year,val in base.items():
                    annual.append(dict(market=market,method=method,bps=bps,lag=lag,year=year,
                                       months=(years==year).sum(),net=val))
                for label,year in [('migliore',best),('2025',2025)]:
                    rest=g.loc[years!=year]
                    drop.append(dict(market=market,method=method,bps=bps,lag=lag,exclude=label,year=year,
                        cagr=annualized(rest,method),reference_U93=annualized(rest,'U93'),
                        reference_U94=annualized(rest,'U94'),historical_U90=annualized(rest,'U90')))
                common.append(dict(market=market,method=method,bps=bps,lag=lag,
                          cagr_to_july=annualized(g[g.end<=pd.Timestamp('2026-07-01')],method)))
            if 'FILTRO_U90' in g:
                for method,field in [('FILTRO_U90','filtered'),('U90','shadow')]:
                    nav=hist[field];dd=nav/nav.cummax()-1
                    details.append(dict(market=market,method=method,bps=bps,lag=lag,
                        cagr=annualized(g,method),maxdd=dd.min(),terminal=nav.iloc[-1]))
    for fn,data in [('annuali',annual),('esclusioni',drop),('comune_v2',common),('sintesi_filtro',details)]:
        pd.DataFrame(data).to_csv(OUT/(fn+'.csv'),index=False,float_format='%.12g')


if __name__=='__main__':
    run()
