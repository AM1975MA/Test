"""Ricostruzione indipendente di ciascun saldo dai soli ordini, prezzi e capitale."""
import argparse
from pathlib import Path
from hashlib import sha256
import numpy as np
import pandas as pd
from fonti import HERE,MARKETS


def verify(m,cache,out):
    with np.load(cache/f'{m}.npz') as raw:
        days=pd.DatetimeIndex(raw['dates']); names=raw['names'];op=pd.DataFrame(raw['op'],index=days,columns=names)
        cl=pd.DataFrame(raw['cl'],index=days,columns=names)
    marked=op.fillna(cl.ffill().shift()); audits=[]
    def read(stem,dates):return pd.read_csv(out/f'{stem}_{m}.csv.gz',parse_dates=dates)
    book=read('NAV',['day']);orders=read('ORDINI',['day','signal']);decisions=read('SCELTE',['date','earliest','executed']);
    all_candidates=read('CANDIDATI',['date']); forecasts=read('PREVISIONI',['date','known','end','latest'])
    assert (forecasts.known<forecasts.date).all() and (forecasts.loc[forecasts.latest.notna(),'latest']<forecasts.loc[forecasts.latest.notna(),'known']).all()
    lookup=all_candidates.set_index(['date','ticker']); extras=[]
    for key,nav in book.groupby(['bps','lag','method']):
        bps,lag,method=key; take=lambda q:q[(q.bps==bps)&(q.lag==lag)&(q.method==method)]
        tr=take(orders);signals=take(decisions)
        assert (tr.day>=tr.signal).all() and (signals.executed.isna() | (signals.executed>=signals.earliest)).all()
        for s in signals[signals.status=='sostituzione'].itertuples():
            record=lookup.loc[(s.date,s.selected)];first=lookup.loc[(s.date,s.a)]
            assert record.reason=='OK' and record.family!=first.family and record.cluster!=first.cluster
            assert s.expected_value>s.incremental_cost and s.selected!=s.b
        share=tr.assign(units=tr.notional/tr.price).pivot_table(index='day',columns='ticker',values='units',aggfunc='sum').reindex(nav.day).fillna(0.).cumsum().shift().fillna(0.)
        cash=10000.-tr.assign(outlay=tr.notional+tr.cost).groupby('day').outlay.sum().reindex(nav.day).fillna(0.).cumsum().shift().fillna(0.)
        portfolio=share.mul(marked.reindex(index=share.index,columns=share.columns)).sum(axis=1)+cash
        error=(portfolio.to_numpy()-nav.nav.to_numpy()); assert max(abs(error))<.001,(key,max(abs(error)))
        px=op.to_numpy()[op.index.get_indexer(tr.day),op.columns.get_indexer(tr.ticker)]
        np.testing.assert_allclose(tr.price,px,rtol=1.e-9);np.testing.assert_allclose(tr.cost,tr.notional.abs()*bps/1.e4+1,rtol=1e-9)
        audits.append(dict(market=m,bps=bps,lag=lag,method=method,orders=len(tr),nav_rows=len(nav),max_cash_ledger_error=max(abs(error))))
    # IC del controllo Faber prima del filtro di calibrazione. Rimane distinto dall'IC delle previsioni emesse.
    forms=decisions.query('method=="BASE" and bps==15 and lag==0').date
    for d,g in forecasts[(forecasts.date.isin(forms)) & forecasts.role.ne('A')].groupby('date'):
        score=g[['ret1','ret3','ret6','ret9','ret12']].mean(axis=1,skipna=False);use=score.notna()&g.y.notna()
        if use.sum()>=3 and score[use].nunique()>1:
            extras.append(dict(market=m,date=d,n=use.sum(),ic_faber_grezzo=score[use].rank().corr(g.loc[use,'y'].rank())))
    return audits,extras


def run(cache,out):
    checks=[];scores=[];econ=[];rank=[]
    for m in MARKETS:
        a,r=verify(m,cache,out);checks+=a;scores+=r
        econ.append(pd.read_csv(out/f'SINTESI_{m}.csv'));rank.append(pd.read_csv(out/f'RANK_{m}.csv'))
    stats=pd.concat(econ,ignore_index=True);stats.to_csv(out/'SINTESI.csv',index=False,float_format='%.11g')
    pd.concat(rank,ignore_index=True).to_csv(out/'RANKING.csv',index=False,float_format='%.11g')
    pd.DataFrame(checks).to_csv(out/'AUDIT.csv',index=False,float_format='%.9g'); pd.DataFrame(scores).to_csv(out/'IC_FABER_GREZZO.csv',index=False,float_format='%.11g')
    breaks=[]
    for (m,lag,method),pair in stats.query('method!="BASE"').groupby(['market','lag','method']):
        a,b=pair.sort_values('bps').delta_medio
        has=a*b<=0 and a!=b
        breaks.append(dict(market=m,lag=lag,method=method,pb_lato_interpolati=15-15*a/(b-a) if has else np.nan,delta_15=a,delta_30=b))
    pd.DataFrame(breaks).to_csv(out/'PAREGGIO.csv',index=False,float_format='%.11g')
    if out.resolve().parent == HERE:
        manifest = HERE/'SHA256SUMS'
        root = HERE
        sources = list(HERE.glob('*.py')) + [HERE/'PROTOCOLLO.md', HERE/'README.md']
    else:
        manifest = out/'SHA256SUMS'
        root = out
        sources = []
    paths = sorted(p for p in sources + list(out.glob('*')) if p.is_file() and p != manifest)
    manifest.write_text(''.join(f'{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root)}\n' for p in paths))
    print(len(checks),'conti ricostruiti, errore massimo',max(a['max_cash_ledger_error'] for a in checks))

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('--cache',type=Path,required=True);cli.add_argument('--out',type=Path,default=HERE/'results');flags=cli.parse_args();run(flags.cache,flags.out)
