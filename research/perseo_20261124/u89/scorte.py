"""Confronto appaiato dell'informazione fisica EIA a parità di settimane ed ETF."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from archivi_u89 import PROJECT,MARKETS,bars,metrics,ranks,u75,save
from portafogli import account
from trasmissione import weekly_close,targets,factors,fit

def weekly(releases,weeks):
    records=[]
    for fri in weeks:
        public=releases[releases.release_date_us.le(fri)].sort_values('week_ending').drop_duplicates('week_ending',keep='last')
        if public.empty:continue
        row=public.iloc[-1]; anchor=row.week_ending
        if (fri-row.release_date_us).days>14:continue
        lookup=public.set_index('week_ending').million_barrels
        past=[lookup.get(anchor-pd.Timedelta(weeks=h),np.nan) for h in (52,4)]
        records.append(dict(week=fri,publication=row.release_date_us,reference=anchor,
                            year=np.log(row.million_barrels/past[0]),month=np.log(row.million_barrels/past[1])))
    series=pd.DataFrame(records).set_index('week').dropna()
    assert (series.publication<=series.index).all()
    return series

def run(cache):
    _,us=bars(cache,'USA');uw=weekly_close(us); ur=ranks('USA')
    stocks=pd.read_csv(PROJECT/'u88/accesso/EIA_SCORTE_PUBBLICATE.csv',parse_dates=['release_date_us','week_ending'])
    physical=weekly(stocks,uw.index)
    save(physical.reset_index(),'SCORTE_NOTI.csv')
    audit=pd.read_csv(PROJECT/'u89/risultati/PREVISIONI.csv.gz',usecols=['date','ticker','family','cluster','rank','market'],parse_dates=['date'])
    plans=[];measures=[];daily=[];history=[];observations=[]
    for market in MARKETS:
        op,cl=bars(cache,market)
        y,end=targets(op,cl,uw.index)
        for day,g in audit[audit.market.eq(market)&audit.date.ge('2023-01-01')].groupby('date'):
            ref=ur.loc[ur.date.le(day),'date'].max()
            x=factors(uw,ur[ur.date.eq(ref)],day)
            both=x.join(physical[['year','month']],how='inner')
            if both.empty or both.index[-1]!=x.index[-1]:
                for label in ('PREZZI','PREZZI_E_SCORTE'):
                    for leg in (1,2):plans.append(dict(market=market,date=day,method=label,leg=leg,ticker='',weight=0.))
                continue
            idx=cl.columns.get_indexer(g.ticker)
            byprice,_,latest=fit(both.iloc[:,:4],y,end,uw.index,day)
            joint,_,_=fit(both,y,end,uw.index,day)
            g=g.assign(PREZZI=byprice[idx],PREZZI_E_SCORTE=joint[idx]).dropna()
            observations.append(g.assign(latest_label=latest,latest_release=physical.at[both.index[-1],'publication']))
            for label in ('PREZZI','PREZZI_E_SCORTE'):
                ordered=g.sort_values([label,'rank','ticker'],ascending=[False,True,True])
                a=ordered.iloc[0];b=ordered[ordered.cluster.ne(a.cluster)].iloc[0]
                for leg,row in enumerate([a,b],1):
                    plans.append(dict(market=market,date=day,method=label,leg=leg,ticker=row.ticker,
                                      forecast=row[label],weight=.5*float(row[label]>0)))
        bench=u75(market).loc['2023-01-01':];op=op.loc[bench.index[0]:]
        for label,g in pd.DataFrame(plans).query('market==@market').groupby('method'):
            for bps,lag in [(15,0),(30,0),(15,1),(30,1)]:
                nav,orders=account(op,g,bench.iloc[0],bps,lag)
                cg,dd=metrics(nav.nav);base,bd=metrics(bench)
                tags=dict(market=market,method=label,bps=bps,lag=lag)
                measures.append(dict(**tags,cagr=cg,maxdd=dd,u75=base,dd_u75=bd))
                history.append(orders.assign(**tags));daily.append(nav.reset_index().assign(**tags))
    save(pd.DataFrame(plans),'PIANI_SCORTE.csv');save(pd.DataFrame(measures),'SINTESI_SCORTE.csv')
    save(pd.concat(observations),'PREVISIONI_SCORTE.csv.gz')
    save(pd.concat(history),'ORDINI_SCORTE.csv.gz');save(pd.concat(daily),'NAV_SCORTE.csv.gz')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cache',type=Path);a=p.parse_args()
    run(a.cache)
