"""Verifica ex post del decile sulle famiglie osservabili del pannello U94."""
from pathlib import Path
import argparse
import sys
import warnings
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent
OUT=HERE/'risultati'
sys.path.insert(0,str(PROJECT/'u94'))
from panel import frame, LAST
from bars import metadata


def count(market,cache):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        panel=frame(market,cache,LAST)[['date','ticker','family','ret']]
    decisions=pd.read_csv(OUT/f'decisioni_{market}.csv.gz',parse_dates=['date'])
    baseline=pd.read_csv(PROJECT/'u91/risultati/selezione_regionale.csv',parse_dates=['date']).query(
        'market==@market').assign(method='U93')
    plans=pd.concat([decisions,baseline],ignore_index=True)
    family=metadata(market).family
    results=[]
    for day,possible in panel.groupby('date'):
        if day.year<2020 or day>=LAST:
            continue
        roster=possible.dropna(subset='ret').set_index('family').ret
        assert roster.index.is_unique
        threshold=roster.nlargest(int(np.ceil(len(roster)/10))).min()
        for row in plans[plans.date.eq(day)].itertuples():
            selected=[family[t] for t in (row.a,row.b) if pd.notna(t)]
            measured=roster.reindex(selected).dropna()
            results.append(dict(date=day,market=market,method=row.method,slots=len(selected),
                measured=len(measured),hits=int(measured.ge(threshold).sum()),available=len(roster)))
    deferred=pd.read_csv(OUT/f'pos_decisioni_{market}.csv.gz',parse_dates=['date','known'])
    starts=deferred[['date','known']].drop_duplicates().sort_values('date')
    with np.load(cache/(market+'.npz')) as bars:
        op=pd.DataFrame(bars['open'],index=pd.DatetimeIndex(bars['dates']),columns=bars['names'])
    for i in range(len(starts)-1):
        day,formation=starts.iloc[i][['date','known']]
        end=starts.iloc[i+1].date
        ids=panel[panel.date.eq(formation)].set_index('family').ticker
        raw=op.loc[end,ids].to_numpy()/op.loc[day,ids].to_numpy()-1
        roster=pd.Series(raw,index=ids.index).dropna()
        threshold=roster.nlargest(int(np.ceil(len(roster)/10))).min()
        for row in deferred[deferred.date.eq(day)].itertuples():
            selected=[family[t] for t in (row.a,row.b) if pd.notna(t)]
            measured=roster.reindex(selected).dropna()
            results.append(dict(date=day,market=market,method=row.method,slots=len(selected),
                measured=len(measured),hits=int(measured.ge(threshold).sum()),available=len(roster)))
    return pd.DataFrame(results)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('cache',type=Path)
    opt=p.parse_args()
    all_rows=pd.concat([count(m,opt.cache) for m in ['USA','EU','TR']])
    all_rows.to_csv(OUT/'vincitori_mensili.csv.gz',index=False)
    all_rows.groupby(['market','method'])[['slots','measured','hits']].sum().reset_index().to_csv(
        OUT/'vincitori.csv',index=False)
