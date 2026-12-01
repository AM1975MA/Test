"""Verifica della concentrazione alla rotazione iniziale di U44."""
import argparse
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from studio import HERE, PROJECT, JULY, START, COMPLETE, MARKETS, Case, account, curves, intervals, read, save, stats, verify_balances
from verifica_tr import prices


def historical_pairs(market, dates, cost):
    archive = read(PROJECT/f'u60/results/SLOT_{market}.csv.gz', parse_dates=['date'])
    starts = archive[archive.bps.eq(cost) & archive.role.eq('A')].set_index('date')
    assert len(starts)==78 and starts.index.is_unique
    plans = []
    for day, row in starts.iterrows():
        if pd.notna(row.old):
            plans.append((day, row.old, row.other, 'U60_DUE_AMMISSIBILI'))
        else:
            assert row.status=='PIANO_NON_A_DUE_AMMISSIBILI'
            plans.append((day, None, None, row.status))
    upcoming = dates[dates>=JULY]
    return plans, upcoming[~upcoming.to_period('M').duplicated()]


def plans(market, cost, nav, data):
    rows, starts = historical_pairs(market, nav.index, cost)
    if market=='USA':
        with ZipFile(next(data.rglob('OLC100_FORWARD_TOP2*.zip'))) as arc:
            follow=read(arc.open('OLC100_FORWARD_TOP2_20261112/USA_OLC19_CONTEXTUAL_FORWARD_TOP2.csv'),
                        parse_dates=['signal_date']).set_index('signal_date').sort_index()
        top=read(PROJECT/'u60/results/TOP10.csv',parse_dates=['date'])
        july=top[top.date.eq(JULY) & top.market.eq('USA')].sort_values('rank').ticker.iloc[:2]
        with ZipFile(next((PROJECT/'archivi').glob('*U44*.zip'))) as arc:
            act=read(arc.open('u44_veto/results/AZIONI.csv'),parse_dates=['date'])
        actions=act[(act.cost==cost)&act.phase.eq('POST_LUGLIO')&act.model.eq('RICCO')].set_index('date')
        for d in starts:
            if d==JULY:
                a,b=july
            else:
                r=follow.loc[follow.index<d].iloc[-1]
                assert (d-r.name).days<=4
                a,b=r.ticker1,r.ticker2
            tag='U44_USA'
            if d in actions.index:
                override=actions.loc[d]
                assert override.original==b
                b=override.ticker
                tag+='_'+override.action
            rows.append((d,a,b,tag))
    elif market=='EU':
        post=read(PROJECT/'u56/results/COPERTURA_RANKING_U44.csv',parse_dates=['date']).set_index('date')
        # U56 reports no second-slot overrides in this extension.
        assert read(PROJECT/'u56/results/VETO_U44.csv').empty
        for d in starts:
            r=post.loc[d]
            rows.append((d,r['first'],r['second'],'U56_DUE'))
    else:
        post=read(PROJECT/'u59/results/COPERTURA_U51.csv',parse_dates=['date']).set_index('date')
        for d in starts:
            pair=post.at[d,'targets_u44'].split('|')
            rows.append((d,*pair,'U59_DUE') if len(pair)==2 else (d,None,None,'U59_TRE'))
    ans=pd.DataFrame(rows,columns=['date','a','b','source']).sort_values('date')
    assert len(ans)==83 and ans.date.is_unique and ans.date.iloc[-1]==COMPLETE
    return ans


def history(data, market, needed):
    tr=market=='TR'
    f='TR1846_OHLCV.npz' if tr else ('USA149' if market=='USA' else 'EU165')+'_ORIGINAL_STATE.npz'
    source='PERSEO_U19_DATI_COMPLETI.zip' if tr else 'PERSEO_U19_CODICE_RISULTATI.zip'
    with ZipFile(next(data.rglob(source))) as arc:
        member,=[x for x in arc.namelist() if x.endswith('/'+f)]
        with np.load(BytesIO(arc.read(member))) as panel:
            indexes=pd.DatetimeIndex(panel['dates'])
            names=pd.Index(panel['names' if tr else 'tickers'])
            cols=names.get_indexer(needed)
            assert all(cols>=0)
            old=pd.DataFrame(panel['C'][:,cols],index=indexes,columns=needed)
            if 'observed' in panel:
                old=old.where(panel['observed'][:,cols])
            else:
                src,=[x for x in arc.namelist() if x.endswith('/USA_CLOSE.pkl')]
                observed=pd.read_pickle(arc.open(src)).reindex(index=indexes,columns=needed)
                old=old.where(observed.notna())
    return old


def closes(data, market, needed, nav):
    old=history(data,market,needed)
    extended=nav.index[nav.index>JULY]
    new=pd.DataFrame(index=extended,columns=needed,dtype=float)
    if market=='TR':
        mapping=read(PROJECT/'u59/results/RACCORDO_ISIN.csv.gz').set_index('isin')
        with ZipFile(next(data.rglob('OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip'))) as arc:
            for t in needed:
                c=prices(arc,t,mapping.at[t,'symbol']).close * mapping.at[t,'scale']
                new[t]=c.reindex(extended)
    else:
        with ZipFile(next(data.rglob('OLC100_20261112_SOURCE_FINAL.zip'))) as src, ZipFile(
                next(data.rglob('OLC100_CAPTURE_RECHECK_20261112.zip'))) as overlap:
            for t in needed:
                name=market+'_'+t+'.csv'
                if 'quotes/'+name not in src.namelist():
                    continue
                a=read(overlap.open('overlap/'+name),parse_dates=['date']).set_index('date')
                b=read(src.open('quotes/'+name),parse_dates=['date']).set_index('date')
                common=old[t].reindex(a.index)/a.adj_close
                if not common.gt(0).any():
                    continue
                scale=common[common.gt(0)].median()
                new[t]=(b.adj_close.where(b.Volume.gt(0) & b.adj_close.gt(0)) * scale).reindex(extended)
    return pd.concat([old,new])


def observe(data, market, nav):
    tables=[plans(market,fee,nav,data).assign(bps=fee) for fee in (15,30)]
    all_plans=pd.concat(tables,ignore_index=True)
    names=sorted(set(all_plans.a.dropna())|set(all_plans.b.dropna()))
    prices=closes(data,market,names,nav)
    rows=[]
    for r in all_plans.itertuples():
        hist=prices.loc[prices.index<r.date].tail(64)
        corr=np.nan; n=0
        if pd.notna(r.a):
            assert r.a!=r.b
            changes=hist[[r.a,r.b]].pct_change(fill_method=None).iloc[1:].dropna()
            n=len(changes)
            if n>=50 and changes.std().gt(0).all():
                corr=changes.iloc[:,0].corr(changes.iloc[:,1])
        rows.append(dict(market=market,bps=r.bps,date=r.date,a=r.a,b=r.b,source=r.source,
                   known=hist.index[-1],n=n,corr=corr))
    return pd.DataFrame(rows)


def orders(rows, nav, case):
    state=1.
    actions={}
    for r in rows.itertuples():
        assert r.known<r.date
        target=.5 if r.corr>=case.trigger else 1.
        if target!=state:
            when=nav.index.get_loc(r.date)+case.lag
            if when<len(nav):
                actions[nav.index[when]]=(target,r.known,np.nan,np.nan)
            state=target
    return actions


def run(data):
    source=curves()
    tables=[]; daily=[]; overview=[]; gaps=[]; all_months=[]; bounds=[]
    calendar=read(PROJECT/'u73/confronto_completo/MESI.csv',parse_dates=['start','end']).query("model=='U44'")
    cases=[Case('BASE',trigger=.8),Case('SOGLIA_70',trigger=.7),Case('SOGLIA_90',trigger=.9),
           Case('RITARDO',trigger=.8,lag=1),Case('COSTI_30',bps=30,trigger=.8,tickets=4),
           Case('STRESS',bps=30,trigger=.8,tickets=4,lag=1)]
    rng=np.random.default_rng(7444)
    draws=((rng.integers(0,82,size=(10000,14))[:,:,None]+np.arange(6))%82).reshape(10000,-1)[:,:82]
    for market in MARKETS:
        signals=observe(data,market,source[market,15])
        tables.append(signals)
        for case in cases:
            nav=source[market,case.bps]
            sig=signals[signals.bps.eq(case.bps)]
            actions=orders(sig,nav,case)
            b=account(nav,actions,case)
            portfolios={'U44':nav,'COPPIA':b.pre}
            if case.name=='BASE':
                verify_balances(nav,b,case)
                avg=b.exposure.iloc[:-1].mean()
                dates=nav.index[~nav.index.to_period('M').duplicated()]
                portfolios['QUOTA_MEDIA']=account(nav,{d:(avg,pd.NaT,np.nan,np.nan) for d in dates},case).pre
                daily.append(b.reset_index().assign(market=market))
                gaps.append(intervals(b).assign(market=market))
                for day in [JULY,COMPLETE,nav.index[len(nav)//3]]:
                    short=nav.loc[:day]
                    np.testing.assert_equal(orders(sig[sig.date<=day],short,case),
                                            {d:x for d,x in actions.items() if d<=day})
                records=[]
                for r in calendar[calendar.market.eq(market)].itertuples():
                    ret=b.pre.at[r.end]/b.pre.at[r.start]-1
                    records.append(dict(market=market,start=r.start,end=r.end,u44=r.net,
                                        protection=ret,delta=ret-r.net))
                m=pd.DataFrame(records);all_months.append(m)
                a=np.log1p(m.protection.to_numpy());u=np.log1p(m.u44.to_numpy())
                factor=365.25/(COMPLETE-START).days
                dist=np.exp(a[draws].sum(axis=1)*factor)-np.exp(u[draws].sum(axis=1)*factor)
                bounds.append(dict(market=market,delta_cagr=np.exp(a.sum()*factor)-np.exp(u.sum()*factor),
                        lower=np.quantile(dist,.025),upper=np.quantile(dist,.975)))
            for window,lo,hi in [('INTERO',START,nav.index[-1]),('82_CICLI',START,COMPLETE),
                       ('FINO_GIUGNO26',START,JULY),('RECENTE',JULY,nav.index[-1]),
                       ('RECENTE_4_CICLI',JULY,COMPLETE),('PRIMA_2024',START,pd.Timestamp('2024-01-02')),
                       ('2024_GIUGNO26',pd.Timestamp('2024-01-02'),JULY)]:
                for method,curve in portfolios.items():
                    overview.append(dict(market=market,case=case.name,window=window,method=method,
                                start=lo,end=hi,**stats(curve.loc[lo:hi])))
    save(pd.concat(tables),'COPPIA_SEGNALI.csv')
    save(pd.concat(daily),'COPPIA_CONTI.csv.gz')
    save(pd.concat(gaps),'COPPIA_EPISODI.csv')
    save(pd.DataFrame(overview),'COPPIA_SINTESI.csv')
    save(pd.concat(all_months),'COPPIA_MESI.csv')
    save(pd.DataFrame(bounds),'COPPIA_INCERTEZZA.csv')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('inputs',type=Path)
    run(cli.parse_args().inputs)
