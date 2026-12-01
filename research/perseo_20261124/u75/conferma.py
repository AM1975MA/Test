"""Conferma delle scelte U44 da parte della classifica locale antecedente."""
from zipfile import ZipFile

import numpy as np
import pandas as pd


def annotated(project, data, signals, read):
    local=read(project/'u60/results/TOP10.csv',usecols=['market','date','known','ticker','rank'],
               parse_dates=['date','known'])
    families=read(project/'u69/FAMIGLIE.csv')
    tr=read(project/'u64/results/CATALOGO_TR.csv')
    catalog={}
    # An ISIN defines one local exposure even when the family is missing on one listing.
    known=families.dropna(subset=['isin','family']).groupby(['market','isin']).family
    assert known.nunique().max()==1
    same_isin=known.first().to_dict()
    for r in families.itertuples():
        family=r.family if pd.notna(r.family) else same_isin.get((r.market,r.isin))
        catalog[r.market,r.ticker]=(r.isin,family)
    assert tr['isin'].is_unique
    for r in tr.itertuples():
        catalog['TR',r.isin]=(r.isin,r.family)
    tr_ids=set(read(project/'u59/results/RACCORDO_ISIN.csv.gz')['isin'])
    def keys(m,t):
        isin,family=catalog.get((m,t),(t if m=='TR' else None,None))
        return ('family',family) if pd.notna(family) else ('isin',isin) if pd.notna(isin) else ('ticker',t)

    all_rosters=[]
    for m in ['USA','EU','TR']:
        pool=tr_ids if m=='TR' else set(families.loc[families.market==m,'ticker'])
        if m=='USA':
            with ZipFile(next(data.rglob('OLC100_FORWARD_TOP2*.zip'))) as arc:
                scores=read(arc.open('OLC100_FORWARD_TOP2_20261112/USA_OLC19_CONTEXTUAL_FORWARD_SCORES.csv'),
                    parse_dates=['signal_date']).rename(columns={'TOP2_CONTEXT_REVALUE_FUSION':'score'})
        else:
            name='u55/results/SCORES_LOCAL_EU.csv' if m=='EU' else 'u59/results/SCORES_LOCAL_TR.csv.gz'
            scores=read(project/name,parse_dates=['signal_date'])
        dates=signals[signals.market==m].date.drop_duplicates().sort_values()
        last_date=dates.iloc[-1]
        for date in dates[dates>=pd.Timestamp('2026-08-01')]:
            known=scores.loc[scores.signal_date<date,'signal_date'].max()
            ranked=scores[(scores.signal_date==known)&scores.ticker.isin(pool)&np.isfinite(scores.score)]
            ranked=ranked.sort_values(['score','ticker'],ascending=[False,True]).head(10)
            assert len(ranked)==10 and 0<(date-known).days<=7
            subset=local[(local.market==m)&(local.date==date)].sort_values('rank')
            if date!=last_date:
                assert list(subset.ticker)==list(ranked.ticker) and (subset.known==known).all()
            else:
                all_rosters.extend(dict(market=m,date=date,known=known,ticker=t,rank=i)
                                   for i,t in enumerate(ranked.ticker,1))
    local=pd.concat([local,pd.DataFrame(all_rosters)],ignore_index=True)
    by_day={(m,d):g.sort_values('rank') for (m,d),g in local.groupby(['market','date'])}
    rows=[]
    for r in signals.itertuples():
        roster=by_day[r.market,r.date]
        assert len(roster)==10 and roster.ticker.nunique()==10
        assert roster.known.max()<=r.known<r.date
        ids=set(roster.ticker); groups={keys(r.market,t) for t in ids}
        found=[];exact=[]
        for t in (r.a,r.b):
            exact.append(t in ids)
            found.append(pd.notna(t) and (t in ids or keys(r.market,t) in groups))
        unique=pd.notna(r.a) and keys(r.market,r.a)!=keys(r.market,r.b)
        rows.append(dict(market=r.market,date=r.date,bps=r.bps,
            local_known=roster.known.max(),families_top10=len(groups),local_a=found[0],local_b=found[1],
            confirmed=all(found) and unique,confirmed_exact=all(exact),top10='|'.join(roster.ticker)))
    return signals.merge(pd.DataFrame(rows),on=['market','date','bps'],validate='one_to_one')
